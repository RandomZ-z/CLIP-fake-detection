"""CLIP 模型微调脚本 - 用于 Deepfake 检测

使用 FFTG_Deepfakes.json 中的数据对 CLIP ViT-L/14 进行对比学习微调,
使模型能够区分真实人脸和伪造人脸。

微调策略:
- 对比学习 (Contrastive Learning): 将伪造图像与其描述拉近, 与真实图像描述推远
- 图像-文本对齐: 使用 llm_result 中的精细化描述作为文本监督信号
- 冻结视觉编码器前 N 层, 仅微调后几层 + 文本投影层

数据格式:
- 每条数据包含 fake_path, real_path, description, llm_result
- llm_result 包含 real_image_captions, fake_image_captions 等精细化描述
- 图像从视频中按帧号提取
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
import re


# ============================================================
# 配置区域
# ============================================================

MODEL_PATH = r"D:\Tools\Trae_workspace\VLFFD-main\CLIP\model\clip-p14-336\AI-ModelScope\clip-vit-large-patch14"
DATA_FILE = r"D:\Tools\Trae_workspace\VLFFD-main\data_me\RAG_original\FFTG_Deepfakes.json"
OUTPUT_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\CLIP\finetuned"
VIDEO_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\archive"

# 训练超参数
BATCH_SIZE = 4
LEARNING_RATE = 5e-6
NUM_EPOCHS = 3
TEMPERATURE = 0.07
MAX_TEXT_LENGTH = 77

# 冻结策略: 冻结视觉编码器前 freeze_vision_layers 层
FREEZE_VISION_LAYERS = 20  # ViT-L/14 共24层, 冻结前20层
WARMUP_STEPS = 100
MAX_GRAD_NORM = 1.0

# 数据划分
TRAIN_RATIO = 0.8
VAL_RATIO = 0.2
SEED = 42

# ============================================================
# 数据集类
# ============================================================


class DeepfakeCLIPDataset(Dataset):
    """Deepfake 检测 CLIP 微调数据集

    从 FFTG JSON 文件中加载数据, 提取视频帧和对应文本描述,
    构建图像-文本对用于对比学习。
    """

    def __init__(self, data_dict, processor, video_dir, split="train",
                 train_ratio=0.8, seed=42):
        """初始化数据集

        Args:
            data_dict: FFTG JSON 数据字典
            processor: CLIP 图像/文本预处理器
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
        if split == "train":
            selected_keys = keys[:split_idx]
        else:
            selected_keys = keys[split_idx:]

        for key in selected_keys:
            item = data_dict[key]
            llm_result = item.get("llm_result", "")
            if not llm_result:
                continue

            parsed = self._parse_llm_result(llm_result)
            if parsed is None:
                continue

            # 从 key 中提取视频名和帧号
            parts = key.strip("/").split("/")
            if len(parts) < 2:
                continue
            video_name = parts[0]
            frame_idx = int(parts[1].replace(".jpg", ""))

            # 构建视频路径
            fake_video = os.path.join(
                video_dir, "DF_manipulated_sequences", f"{video_name}.mp4"
            )
            real_id = video_name.split("_")[0]
            real_video = os.path.join(
                video_dir, "FF_original sequences",
                "FF_original sequences", f"{real_id}.mp4"
            )

            if not os.path.exists(fake_video) or not os.path.exists(real_video):
                continue

            # 伪造图像样本
            fake_captions = parsed.get("fake_image_captions", [])
            if fake_captions:
                caption = random.choice(fake_captions) if split == "train" else fake_captions[0]
                self.samples.append({
                    "video_path": fake_video,
                    "frame_idx": frame_idx,
                    "caption": caption,
                    "label": "fake"
                })

            # 真实图像样本
            real_captions = parsed.get("real_image_captions", [])
            if real_captions:
                caption = random.choice(real_captions) if split == "train" else real_captions[0]
                self.samples.append({
                    "video_path": real_video,
                    "frame_idx": frame_idx,
                    "caption": caption,
                    "label": "real"
                })

        print(f"[{split}] 数据集大小: {len(self.samples)} 条")

    def _parse_llm_result(self, llm_result_str):
        """解析 llm_result 字段, 提取文本描述

        Args:
            llm_result_str: llm_result 字符串

        Returns:
            解析后的字典, 或 None
        """
        if not llm_result_str:
            return None

        # 去除 markdown 代码块包裹
        text = llm_result_str
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("\n"):
            text = text[1:]
        if text.endswith("\n```"):
            text = text[:-4]
        elif text.endswith("```"):
            text = text[:-3]

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return None

    def __len__(self):
        """返回数据集大小"""
        return len(self.samples)

    def __getitem__(self, idx):
        """获取单个样本

        Args:
            idx: 样本索引

        Returns:
            包含 pixel_values, input_ids, attention_mask, label 的字典
        """
        sample = self.samples[idx]

        # 从视频中提取帧
        image = self._extract_frame(sample["video_path"], sample["frame_idx"])

        # 处理图像和文本
        inputs = self.processor(
            text=[sample["caption"]],
            images=[image],
            return_tensors="pt",
            padding="max_length",
            max_length=MAX_TEXT_LENGTH,
            truncation=True
        )

        label = 1 if sample["label"] == "fake" else 0

        return {
            "pixel_values": inputs["pixel_values"].squeeze(0),
            "input_ids": inputs["input_ids"].squeeze(0),
            "attention_mask": inputs["attention_mask"].squeeze(0),
            "label": torch.tensor(label, dtype=torch.long)
        }

    def _extract_frame(self, video_path, frame_idx):
        """从视频中提取指定帧

        Args:
            video_path: 视频文件路径
            frame_idx: 帧索引

        Returns:
            PIL Image 对象
        """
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

        # 如果提取失败, 返回空白图像
        return Image.new("RGB", (224, 224), (128, 128, 128))


# ============================================================
# 微调模型
# ============================================================


class CLIPFineTuner(nn.Module):
    """CLIP 微调模型, 添加 Deepfake 检测分类头

    在 CLIP 模型基础上添加:
    1. 视觉特征投影头 (用于伪造检测)
    2. 融合分类器 (结合视觉和文本特征)
    """

    def __init__(self, clip_model, freeze_vision_layers=20):
        """初始化微调模型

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

        # 冻结文本编码器 (保留微调最后2层)
        text_encoder = self.clip.text_model
        for i, layer in enumerate(text_encoder.encoder.layers):
            if i < 10:  # 冻结前10层
                for param in layer.parameters():
                    param.requires_grad = False

        # 冻结 embedding 层
        for param in vision_encoder.embeddings.parameters():
            param.requires_grad = False
        for param in text_encoder.embeddings.parameters():
            param.requires_grad = False

        # 添加伪造检测分类头
        projection_dim = self.clip.config.projection_dim  # 768
        vision_hidden = self.clip.config.vision_config.hidden_size  # 1024
        text_hidden = self.clip.config.text_config.hidden_size  # 768

        self.forgery_classifier = nn.Sequential(
            nn.Linear(projection_dim * 2, 512),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(512, 2)  # 2分类: real / fake
        )

    def forward(self, pixel_values, input_ids, attention_mask):
        """前向传播

        Args:
            pixel_values: 图像像素值
            input_ids: 文本 token IDs
            attention_mask: 注意力掩码

        Returns:
            logits: 分类 logits
            image_features: 图像特征
            text_features: 文本特征
        """
        # 获取 CLIP 特征
        vision_outputs = self.clip.vision_model(pixel_values=pixel_values)
        text_outputs = self.clip.text_model(
            input_ids=input_ids,
            attention_mask=attention_mask
        )

        image_features = vision_outputs.pooler_output
        text_features = text_outputs.pooler_output

        # 投影到共享空间
        image_features = self.clip.visual_projection(image_features)
        text_features = self.clip.text_projection(text_features)

        # 归一化
        image_features = F.normalize(image_features, dim=-1)
        text_features = F.normalize(text_features, dim=-1)

        # 伪造检测分类
        combined = torch.cat([image_features, text_features], dim=-1)
        logits = self.forgery_classifier(combined)

        return logits, image_features, text_features


# ============================================================
# 训练函数
# ============================================================


def contrastive_loss(image_features, text_features, temperature=0.07):
    """计算对比学习损失 (InfoNCE)

    Args:
        image_features: 归一化后的图像特征
        text_features: 归一化后的文本特征
        temperature: 温度参数

    Returns:
        对比损失值
    """
    logits = (image_features @ text_features.T) / temperature
    labels = torch.arange(logits.shape[0], device=logits.device)
    loss_i2t = F.cross_entropy(logits, labels)
    loss_t2i = F.cross_entropy(logits.T, labels)
    return (loss_i2t + loss_t2i) / 2


def train_one_epoch(model, dataloader, optimizer, scheduler, device, epoch):
    """训练一个 epoch

    Args:
        model: 微调模型
        dataloader: 训练数据加载器
        optimizer: 优化器
        scheduler: 学习率调度器
        device: 计算设备
        epoch: 当前 epoch

    Returns:
        平均损失值
    """
    model.train()
    total_loss = 0
    total_cls_loss = 0
    total_con_loss = 0
    correct = 0
    total = 0

    pbar = tqdm(dataloader, desc=f"Epoch {epoch+1}")
    for batch in pbar:
        pixel_values = batch["pixel_values"].to(device)
        input_ids = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        labels = batch["label"].to(device)

        optimizer.zero_grad()

        logits, image_features, text_features = model(
            pixel_values, input_ids, attention_mask
        )

        # 分类损失
        cls_loss = F.cross_entropy(logits, labels)

        # 对比损失
        con_loss = contrastive_loss(image_features, text_features, TEMPERATURE)

        # 总损失
        loss = cls_loss + 0.5 * con_loss

        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), MAX_GRAD_NORM)
        optimizer.step()
        scheduler.step()

        total_loss += loss.item()
        total_cls_loss += cls_loss.item()
        total_con_loss += con_loss.item()

        preds = logits.argmax(dim=-1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)

        pbar.set_postfix({
            "loss": f"{loss.item():.4f}",
            "cls": f"{cls_loss.item():.4f}",
            "con": f"{con_loss.item():.4f}",
            "acc": f"{correct/total:.4f}"
        })

    avg_loss = total_loss / len(dataloader)
    avg_cls = total_cls_loss / len(dataloader)
    avg_con = total_con_loss / len(dataloader)
    accuracy = correct / total

    return avg_loss, avg_cls, avg_con, accuracy


def validate(model, dataloader, device):
    """验证模型

    Args:
        model: 微调模型
        dataloader: 验证数据加载器
        device: 计算设备

    Returns:
        验证损失和准确率
    """
    model.eval()
    total_loss = 0
    correct = 0
    total = 0

    with torch.no_grad():
        for batch in tqdm(dataloader, desc="Validating"):
            pixel_values = batch["pixel_values"].to(device)
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["label"].to(device)

            logits, image_features, text_features = model(
                pixel_values, input_ids, attention_mask
            )

            cls_loss = F.cross_entropy(logits, labels)
            con_loss = contrastive_loss(image_features, text_features, TEMPERATURE)
            loss = cls_loss + 0.5 * con_loss

            total_loss += loss.item()
            preds = logits.argmax(dim=-1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

    avg_loss = total_loss / len(dataloader)
    accuracy = correct / total

    return avg_loss, accuracy


# ============================================================
# 主函数
# ============================================================


def main():
    """主函数: 加载数据和模型, 执行微调训练"""
    print("=" * 60)
    print("CLIP 微调 - Deepfake 检测")
    print("=" * 60)

    # 设置设备
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"设备: {device}")

    # 加载数据
    print("\n加载数据...")
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data_dict = json.load(f)
    print(f"数据总量: {len(data_dict)} 条")

    # 加载模型和处理器
    print("\n加载 CLIP 模型...")
    processor = CLIPProcessor.from_pretrained(MODEL_PATH)
    clip_model = CLIPModel.from_pretrained(MODEL_PATH)
    print(f"模型参数量: {sum(p.numel() for p in clip_model.parameters()) / 1e6:.1f}M")

    # 创建数据集
    print("\n创建数据集...")
    train_dataset = DeepfakeCLIPDataset(
        data_dict, processor, VIDEO_DIR, split="train",
        train_ratio=TRAIN_RATIO, seed=SEED
    )
    val_dataset = DeepfakeCLIPDataset(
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

    # 创建微调模型
    print("\n创建微调模型...")
    model = CLIPFineTuner(clip_model, freeze_vision_layers=FREEZE_VISION_LAYERS)
    model = model.to(device)

    # 统计可训练参数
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

    # 学习率调度器 (线性预热 + 余弦退火)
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
    print(f"  Total steps: {total_steps}")
    print()

    best_val_acc = 0
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for epoch in range(NUM_EPOCHS):
        train_loss, cls_loss, con_loss, train_acc = train_one_epoch(
            model, train_loader, optimizer, scheduler, device, epoch
        )

        val_loss, val_acc = validate(model, val_loader, device)

        print(f"\nEpoch {epoch+1}/{NUM_EPOCHS}:")
        print(f"  Train Loss: {train_loss:.4f} "
              f"(cls: {cls_loss:.4f}, con: {con_loss:.4f}) "
              f"Acc: {train_acc:.4f}")
        print(f"  Val Loss: {val_loss:.4f} Acc: {val_acc:.4f}")

        # 保存最佳模型
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            model.clip.save_pretrained(os.path.join(OUTPUT_DIR, "best"))
            processor.save_pretrained(os.path.join(OUTPUT_DIR, "best"))
            print(f"  >> 保存最佳模型 (val_acc: {val_acc:.4f})")

        # 保存每个 epoch 的检查点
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
