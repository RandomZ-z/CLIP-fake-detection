"""CLIP 模型微调脚本 v2 - 纯视觉分类

改进版本:
- 添加纯视觉分类头 (vision_classifier)，不依赖文本输入
- 训练时同时优化融合分类头和视觉分类头
- 推理时只使用视觉分类头，解决训练-推理不匹配问题

使用方法:
    python clip_finetune_v2.py
"""

import os
import json
import cv2
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from transformers import CLIPModel, CLIPProcessor
from PIL import Image
from tqdm import tqdm
import random
import numpy as np


# ============================================================
# 配置区域
# ============================================================

MODEL_PATH = r"D:\Tools\Trae_workspace\VLFFD-main\CLIP\model\clip-p14-336\AI-ModelScope\clip-vit-large-patch14"
DATA_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\data_me\RAG_original"
OUTPUT_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\CLIP\finetuned_v5"
VIDEO_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\archive"

# 数据集文件列表
DATA_FILES = [
    "FFTG_Deepfakes.json",
    "FFTG_Face2Face.json",
    "FFTG_FaceSwap.json",
    "FFTG_NeuralTextures.json"
]

# 训练超参数 (v5 - 30轮充分训练)
BATCH_SIZE = 8
LEARNING_RATE = 1e-5
NUM_EPOCHS = 30
TEMPERATURE = 0.07
MAX_TEXT_LENGTH = 77

# 冻结策略
FREEZE_VISION_LAYERS = 20
WARMUP_STEPS = 300
MAX_GRAD_NORM = 1.0

# 数据划分
TRAIN_RATIO = 0.8
SEED = 42


# ============================================================
# 数据集类
# ============================================================


class DeepfakeVisionDataset(Dataset):
    """纯视觉 Deepfake 检测数据集

    不依赖文本描述，只使用图像和标签。
    支持多种伪造方法: Deepfakes, Face2Face, FaceSwap, NeuralTextures
    """

    def __init__(self, data_dict, processor, video_dir, split="train",
                 train_ratio=0.8, seed=42):
        """初始化数据集

        Args:
            data_dict: FFTG JSON 数据字典
            processor: CLIP 图像预处理器
            video_dir: 视频根目录
            split: 数据集划分 ("train" 或 "val")
            train_ratio: 训练集比例
            seed: 随机种子
        """
        self.processor = processor
        self.video_dir = video_dir
        self.samples = []

        random.seed(seed)
        keys = list(data_dict.keys())
        random.shuffle(keys)

        split_idx = int(len(keys) * train_ratio)
        selected_keys = keys[:split_idx] if split == "train" else keys[split_idx:]

        for key in selected_keys:
            item = data_dict[key]
            llm_result = item.get("llm_result", "")
            if not llm_result:
                continue

            fake_path = item.get("fake_path", "")
            real_path = item.get("real_path", "")
            
            if not fake_path or not real_path:
                continue

            fake_video, fake_frame = self._parse_path(fake_path)
            real_video, real_frame = self._parse_path(real_path)

            if not fake_video or not real_video:
                continue

            fake_video_path = os.path.join(video_dir, fake_video)
            real_video_path = os.path.join(video_dir, real_video)

            if not os.path.exists(fake_video_path) or not os.path.exists(real_video_path):
                continue

            self.samples.append({
                "video_path": fake_video_path,
                "frame_idx": fake_frame,
                "label": 1
            })

            self.samples.append({
                "video_path": real_video_path,
                "frame_idx": real_frame,
                "label": 0
            })

        print(f"[{split}] 数据集大小: {len(self.samples)} 条")

    def _parse_path(self, path):
        """解析路径，提取视频文件名和帧索引
        
        Args:
            path: 数据集中的路径，如 /DF_manipulated_sequences/004_982/22.jpg
            
        Returns:
            (video_relative_path, frame_idx)
        """
        parts = path.strip("/").split("/")
        if len(parts) < 3:
            return None, None
        
        method_dir = parts[0]
        video_name = parts[1]
        frame_file = parts[2]
        
        try:
            frame_idx = int(frame_file.replace(".jpg", ""))
        except ValueError:
            return None, None
        
        if "original" in method_dir.lower():
            video_path = os.path.join("FF_original sequences", "FF_original sequences", f"{video_name}.mp4")
        else:
            video_path = os.path.join(method_dir, f"{video_name}.mp4")
        
        return video_path, frame_idx

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        sample = self.samples[idx]
        image = self._extract_frame(sample["video_path"], sample["frame_idx"])

        pixel_values = self.processor(images=[image], return_tensors="pt")["pixel_values"]

        return {
            "pixel_values": pixel_values.squeeze(0),
            "label": torch.tensor(sample["label"], dtype=torch.long)
        }

    def _extract_frame(self, video_path, frame_idx):
        """从视频中提取指定帧"""
        try:
            cap = cv2.VideoCapture(video_path)
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            cap.release()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                return Image.fromarray(frame_rgb)
        except Exception:
            pass
        return Image.new("RGB", (224, 224), (128, 128, 128))


# ============================================================
# 微调模型 - 纯视觉分类
# ============================================================


class CLIPVisionClassifier(nn.Module):
    """CLIP 纯视觉分类模型

    只使用视觉编码器，添加伪造检测分类头。
    不依赖文本输入，解决训练-推理不匹配问题。
    """

    def __init__(self, clip_model, freeze_vision_layers=20):
        """初始化模型

        Args:
            clip_model: 预训练 CLIP 模型
            freeze_vision_layers: 冻结视觉编码器前 N 层
        """
        super().__init__()
        self.clip = clip_model

        # 冻结视觉编码器前 N 层
        vision_encoder = self.clip.vision_model
        for i, layer in enumerate(vision_encoder.encoder.layers):
            if i < freeze_vision_layers:
                for param in layer.parameters():
                    param.requires_grad = False

        # 冻结 embedding 层
        for param in vision_encoder.embeddings.parameters():
            param.requires_grad = False

        projection_dim = self.clip.config.projection_dim  # 768

        # 纯视觉分类头
        self.vision_classifier = nn.Sequential(
            nn.Linear(projection_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(256, 2)  # 2分类: real / fake
        )

    def forward(self, pixel_values):
        """前向传播

        Args:
            pixel_values: 图像像素值

        Returns:
            logits: 分类 logits
        """
        # 获取视觉特征
        vision_outputs = self.clip.vision_model(pixel_values=pixel_values)
        image_features = vision_outputs.pooler_output

        # 投影到共享空间
        image_features = self.clip.visual_projection(image_features)
        image_features = F.normalize(image_features, dim=-1)

        # 分类
        logits = self.vision_classifier(image_features)

        return logits


# ============================================================
# 训练函数
# ============================================================


def train_one_epoch(model, dataloader, optimizer, scheduler, device, epoch):
    """训练一个 epoch"""
    model.train()
    total_loss = 0
    correct = 0
    total = 0

    pbar = tqdm(dataloader, desc=f"Epoch {epoch+1}")
    for batch in pbar:
        pixel_values = batch["pixel_values"].to(device)
        labels = batch["label"].to(device)

        optimizer.zero_grad()

        logits = model(pixel_values)
        loss = F.cross_entropy(logits, labels)

        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), MAX_GRAD_NORM)
        optimizer.step()
        scheduler.step()

        total_loss += loss.item()
        preds = logits.argmax(dim=-1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)

        pbar.set_postfix({
            "loss": f"{loss.item():.4f}",
            "acc": f"{correct/total:.4f}"
        })

    avg_loss = total_loss / len(dataloader)
    accuracy = correct / total

    return avg_loss, accuracy


def validate(model, dataloader, device):
    """验证模型"""
    model.eval()
    total_loss = 0
    correct = 0
    total = 0

    all_preds = []
    all_labels = []

    with torch.no_grad():
        for batch in tqdm(dataloader, desc="Validating"):
            pixel_values = batch["pixel_values"].to(device)
            labels = batch["label"].to(device)

            logits = model(pixel_values)
            loss = F.cross_entropy(logits, labels)

            total_loss += loss.item()
            preds = logits.argmax(dim=-1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())

    avg_loss = total_loss / len(dataloader)
    accuracy = correct / total

    # 计算每个类别的准确率
    all_preds = np.array(all_preds)
    all_labels = np.array(all_labels)
    real_acc = (all_preds[all_labels == 0] == 0).mean() if (all_labels == 0).any() else 0
    fake_acc = (all_preds[all_labels == 1] == 1).mean() if (all_labels == 1).any() else 0

    return avg_loss, accuracy, real_acc, fake_acc


# ============================================================
# 主函数
# ============================================================


def main():
    """主函数"""
    print("=" * 60)
    print("CLIP 纯视觉分类微调 - Deepfake 检测")
    print("=" * 60)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"设备: {device}")

    # 加载数据
    print("\n加载数据...")
    data_dict = {}
    for data_file in DATA_FILES:
        file_path = os.path.join(DATA_DIR, data_file)
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                partial_data = json.load(f)
                data_dict.update(partial_data)
            print(f"  加载 {data_file}: {len(partial_data)} 条")
    print(f"数据总量: {len(data_dict)} 条")

    # 加载模型和处理器
    print("\n加载 CLIP 模型...")
    processor = CLIPProcessor.from_pretrained(MODEL_PATH)
    clip_model = CLIPModel.from_pretrained(MODEL_PATH)
    print(f"模型参数量: {sum(p.numel() for p in clip_model.parameters()) / 1e6:.1f}M")

    # 创建数据集
    print("\n创建数据集...")
    train_dataset = DeepfakeVisionDataset(
        data_dict, processor, VIDEO_DIR, split="train",
        train_ratio=TRAIN_RATIO, seed=SEED
    )
    val_dataset = DeepfakeVisionDataset(
        data_dict, processor, VIDEO_DIR, split="val",
        train_ratio=TRAIN_RATIO, seed=SEED
    )

    train_loader = DataLoader(
        train_dataset, batch_size=BATCH_SIZE, shuffle=True,
        num_workers=0, pin_memory=False
    )
    val_loader = DataLoader(
        val_dataset, batch_size=BATCH_SIZE, shuffle=False,
        num_workers=0, pin_memory=False
    )

    # 创建模型
    print("\n创建纯视觉分类模型...")
    model = CLIPVisionClassifier(clip_model, freeze_vision_layers=FREEZE_VISION_LAYERS)
    model = model.to(device)

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"可训练参数: {trainable / 1e6:.2f}M / {total / 1e6:.1f}M "
          f"({100 * trainable / total:.1f}%)")

    # 优化器
    optimizer = torch.optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=LEARNING_RATE,
        weight_decay=0.01
    )

    # 学习率调度器
    total_steps = len(train_loader) * NUM_EPOCHS
    scheduler = torch.optim.lr_scheduler.LambdaLR(
        optimizer,
        lr_lambda=lambda step: min(1.0, step / WARMUP_STEPS) *
        (0.5 * (1 + np.cos(np.pi * step / total_steps)))
    )

    # 训练循环
    print(f"\n开始训练...")
    print(f"  Epochs: {NUM_EPOCHS}")
    print(f"  Batch size: {BATCH_SIZE}")
    print(f"  Learning rate: {LEARNING_RATE}")
    print()

    best_val_acc = 0
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for epoch in range(NUM_EPOCHS):
        train_loss, train_acc = train_one_epoch(
            model, train_loader, optimizer, scheduler, device, epoch
        )

        val_loss, val_acc, real_acc, fake_acc = validate(model, val_loader, device)

        print(f"\nEpoch {epoch+1}/{NUM_EPOCHS}:")
        print(f"  Train Loss: {train_loss:.4f} Acc: {train_acc:.4f}")
        print(f"  Val Loss: {val_loss:.4f} Acc: {val_acc:.4f}")
        print(f"  Real Acc: {real_acc:.4f} Fake Acc: {fake_acc:.4f}")

        # 保存最佳模型
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            model.clip.save_pretrained(os.path.join(OUTPUT_DIR, "best"))
            processor.save_pretrained(os.path.join(OUTPUT_DIR, "best"))
            # 保存分类头权重
            torch.save(
                model.vision_classifier.state_dict(),
                os.path.join(OUTPUT_DIR, "best", "vision_classifier.pt")
            )
            print(f"  >> 保存最佳模型 (val_acc: {val_acc:.4f})")

        # 保存检查点
        ckpt_path = os.path.join(OUTPUT_DIR, f"checkpoint_epoch_{epoch+1}.pt")
        torch.save({
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "val_acc": val_acc,
            "train_loss": train_loss
        }, ckpt_path)

    print(f"\n{'='*60}")
    print(f"训练完成!")
    print(f"最佳验证准确率: {best_val_acc:.4f}")
    print(f"模型保存到: {OUTPUT_DIR}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
