"""CLIP 伪脸检测推理脚本

使用微调后的 CLIP 模型对单张图像进行 Deepfake 检测,
输出检测结果: 真实人脸 (Real) 或 伪造人脸 (Fake) 及置信度。

使用方法:
    python clip_inference.py --image <图片路径>
    python clip_inference.py --image <图片路径> --model <模型路径>

示例:
    python clip_inference.py --image test.jpg
    python clip_inference.py --image D:/photos/suspect.jpg --model CLIP/finetuned/best
"""

import os
import sys
import json
import argparse
import torch
import torch.nn as nn
import torch.nn.functional as F
from transformers import CLIPModel, CLIPProcessor
from PIL import Image


# ============================================================
# 微调模型定义 (与训练时一致)
# ============================================================


class CLIPFineTuner(nn.Module):
    """CLIP 微调模型, 包含伪造检测分类头"""

    def __init__(self, clip_model, freeze_vision_layers=20):
        super().__init__()
        self.clip = clip_model

        # 冻结视觉编码器前 N 层
        vision_encoder = self.clip.vision_model
        for i, layer in enumerate(vision_encoder.encoder.layers):
            if i < freeze_vision_layers:
                for param in layer.parameters():
                    param.requires_grad = False

        text_encoder = self.clip.text_model
        for i, layer in enumerate(text_encoder.encoder.layers):
            if i < 10:
                for param in layer.parameters():
                    param.requires_grad = False

        for param in vision_encoder.embeddings.parameters():
            param.requires_grad = False
        for param in text_encoder.embeddings.parameters():
            param.requires_grad = False

        projection_dim = self.clip.config.projection_dim

        self.forgery_classifier = nn.Sequential(
            nn.Linear(projection_dim * 2, 512),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(512, 2)
        )

    def forward(self, pixel_values, input_ids, attention_mask):
        vision_outputs = self.clip.vision_model(pixel_values=pixel_values)
        text_outputs = self.clip.text_model(
            input_ids=input_ids,
            attention_mask=attention_mask
        )

        image_features = vision_outputs.pooler_output
        text_features = text_outputs.pooler_output

        image_features = self.clip.visual_projection(image_features)
        text_features = self.clip.text_projection(text_features)

        image_features = F.normalize(image_features, dim=-1)
        text_features = F.normalize(text_features, dim=-1)

        combined = torch.cat([image_features, text_features], dim=-1)
        logits = self.forgery_classifier(combined)

        return logits, image_features, text_features


def load_model(model_path, device):
    """加载微调后的 CLIP 模型

    Args:
        model_path: 模型保存路径
        device: 计算设备

    Returns:
        model: 微调后的模型
        processor: CLIP 预处理器
    """
    print(f"加载模型: {model_path}")

    processor = CLIPProcessor.from_pretrained(model_path)
    clip_model = CLIPModel.from_pretrained(model_path)

    model = CLIPFineTuner(clip_model, freeze_vision_layers=20)

    # 尝试加载完整检查点中的分类头权重
    ckpt_files = [f for f in os.listdir(os.path.dirname(model_path))
                  if f.startswith("checkpoint_epoch_") and f.endswith(".pt")]
    if ckpt_files:
        latest_ckpt = sorted(ckpt_files)[-1]
        ckpt_path = os.path.join(os.path.dirname(model_path), latest_ckpt)
        print(f"  加载检查点: {latest_ckpt}")
        checkpoint = torch.load(ckpt_path, map_location=device, weights_only=False)
        model.load_state_dict(checkpoint["model_state_dict"])
    else:
        print("  未找到检查点, 使用基础模型权重")

    model = model.to(device)
    model.eval()

    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  总参数量: {total_params / 1e6:.1f}M")
    print(f"  可训练参数: {trainable_params / 1e6:.2f}M")

    return model, processor


def predict_image(image_path, model, processor, device):
    """对单张图像进行伪脸检测

    Args:
        image_path: 图像文件路径
        model: 微调后的模型
        processor: CLIP 预处理器
        device: 计算设备

    Returns:
        result: 包含预测结果的字典
    """
    # 加载并预处理图像
    if not os.path.exists(image_path):
        return {"error": f"文件不存在: {image_path}"}

    try:
        image = Image.open(image_path).convert("RGB")
    except Exception as e:
        return {"error": f"无法读取图像: {str(e)}"}

    # 构造查询文本
    query_text = "Analyze this face image for signs of digital manipulation, deepfake artifacts, or AI-generated features."

    inputs = processor(
        text=[query_text],
        images=[image],
        return_tensors="pt",
        padding="max_length",
        max_length=77,
        truncation=True
    )

    pixel_values = inputs["pixel_values"].to(device)
    input_ids = inputs["input_ids"].to(device)
    attention_mask = inputs["attention_mask"].to(device)

    # 推理
    with torch.no_grad():
        logits, image_features, text_features = model(
            pixel_values, input_ids, attention_mask
        )
        probs = F.softmax(logits, dim=-1)

    real_prob = probs[0][0].item()
    fake_prob = probs[0][1].item()
    prediction = "fake" if fake_prob > real_prob else "real"
    confidence = max(real_prob, fake_prob)

    result = {
        "image": image_path,
        "prediction": prediction,
        "confidence": confidence,
        "real_probability": real_prob,
        "fake_probability": fake_prob,
        "details": {
            "label": "伪造人脸 (Fake)" if prediction == "fake" else "真实人脸 (Real)",
            "confidence_pct": f"{confidence * 100:.2f}%",
            "is_fake": prediction == "fake",
            "threshold": 0.5
        }
    }

    return result


def format_result(result):
    """格式化输出结果

    Args:
        result: 预测结果字典

    Returns:
        格式化的字符串
    """
    if "error" in result:
        return f"[ERROR] {result['error']}"

    lines = []
    lines.append("=" * 50)
    lines.append("  Deepfake 检测结果")
    lines.append("=" * 50)
    lines.append(f"  图像: {os.path.basename(result['image'])}")
    lines.append("-" * 50)
    lines.append(f"  预测结果: {result['details']['label']}")
    lines.append(f"  置信度:   {result['details']['confidence_pct']}")
    lines.append(f"  真实概率: {result['real_probability']*100:.2f}%")
    lines.append(f"  伪造概率: {result['fake_probability']*100:.2f}%")
    lines.append("=" * 50)

    if result["fake_probability"] > 0.7:
        lines.append("  >> 高度疑似伪造图像 <<")
    elif result["fake_probability"] > 0.5:
        lines.append("  >> 可能为伪造图像 <<")
    else:
        lines.append("  >> 基本判定为真实图像 <<")

    return "\n".join(lines)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="CLIP 伪脸检测推理")
    parser.add_argument("--image", type=str, required=True,
                        help="待检测图像路径")
    parser.add_argument("--model", type=str,
                        default=r"D:\Tools\Trae_workspace\VLFFD-main\CLIP\finetuned\best",
                        help="微调后模型路径")
    args = parser.parse_args()

    # 设置设备
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"设备: {device}\n")

    # 加载模型
    model, processor = load_model(args.model, device)

    # 执行预测
    print(f"\n检测图像: {args.image}\n")
    result = predict_image(args.image, model, processor, device)

    # 输出结果
    output = format_result(result)
    print(output)

    # 保存 JSON 结果
    output_json = args.image.rsplit(".", 1)[0] + "_detection_result.json"
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存到: {output_json}")


if __name__ == "__main__":
    main()
