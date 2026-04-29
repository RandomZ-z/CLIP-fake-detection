"""CLIP 伪脸检测 Flask API 服务 v3

使用纯视觉分类模型 + 多提示文本引导增强检测。
通过精心设计的文本提示策略提升检测置信度。

启动方式:
    python clip_api_server.py --port 5000
"""

import os
import json
import uuid
import base64
import time
import argparse
import threading
from datetime import datetime
from io import BytesIO

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from PIL import Image
from transformers import CLIPModel, CLIPProcessor, CLIPTokenizer

# ============================================================
# 配置
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = r"D:\Tools\Trae_workspace\VLFFD-main\CLIP\finetuned_v5\best"
CKPT_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\CLIP\finetuned_v5"

app = Flask(__name__)
CORS(app)

model = None
processor = None
tokenizer = None
device = None

tasks = {}
history_lock = threading.Lock()


# ============================================================
# 多提示文本策略 - 用于增强检测置信度
# ============================================================


class TextPromptStrategy:
    """多提示文本引导检测策略
    
    使用多个精心设计的文本描述，从不同角度评估图像，
    提升检测的鲁棒性和置信度。
    """

    # 真实人脸的文本提示集合（从多个维度描述）
    REAL_PROMPTS = [
        "a photo of a real authentic human face with natural skin texture and pores",
        "genuine facial photograph with realistic lighting, shadows, and natural imperfections",
        "authentic face showing consistent skin tone with subtle variations and fine details",
        "real human face with natural asymmetry, realistic eye reflections, and organic features",
        "photograph of a genuine person with natural hair texture and lifelike skin micro-details",
        "authentic portrait with coherent facial anatomy and physically plausible proportions",
        "real face image displaying natural capillary patterns and realistic skin translucency",
        "genuine human face with consistent illumination and natural color gradients across skin",
    ]

    # 伪造人脸的文本提示集合（涵盖多种伪造痕迹）
    FAKE_PROMPTS = [
        "a digitally manipulated deepfake face with visible blending artifacts at boundaries",
        "AI-generated synthetic fake face showing unnatural edge patterns and texture inconsistencies",
        "computer-generated face image with artificial smoothness and missing skin micro-details",
        "manipulated facial photograph exhibiting ghosting effects and unnatural transitions",
        "deepfake image with inconsistent lighting across facial regions and unnatural shadows",
        "synthetic face showing blending artifacts around eyes, nose, and mouth areas",
        "digitally altered face with sharp gradient changes and unrealistic skin uniformity",
        "AI-created fake face lacking natural imperfections and showing artificial perfection",
    ]

    @classmethod
    def get_all_prompts(cls):
        """获取所有文本提示及标签"""
        prompts = []
        labels = []
        
        for prompt in cls.REAL_PROMPTS:
            prompts.append(prompt)
            labels.append(0)  # 真实
            
        for prompt in cls.FAKE_PROMPTS:
            prompts.append(prompt)
            labels.append(1)  # 伪造
            
        return prompts, labels


# ============================================================
# 纯视觉分类模型
# ============================================================


class CLIPVisionClassifier(nn.Module):
    """CLIP 纯视觉分类模型"""

    def __init__(self, clip_model, freeze_vision_layers=20):
        super().__init__()
        self.clip = clip_model

        vision_encoder = self.clip.vision_model
        for i, layer in enumerate(vision_encoder.encoder.layers):
            if i < freeze_vision_layers:
                for param in layer.parameters():
                    param.requires_grad = False

        for param in vision_encoder.embeddings.parameters():
            param.requires_grad = False

        projection_dim = self.clip.config.projection_dim

        self.vision_classifier = nn.Sequential(
            nn.Linear(projection_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(512, 256),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(256, 2)
        )

    def forward(self, pixel_values):
        vision_outputs = self.clip.vision_model(pixel_values=pixel_values)
        image_features = vision_outputs.pooler_output
        image_features = self.clip.visual_projection(image_features)
        image_features = F.normalize(image_features, dim=-1)
        logits = self.vision_classifier(image_features)
        return logits


def load_model():
    """全局加载模型"""
    global model, processor, tokenizer, device

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[API] 设备: {device}")

    print(f"[API] 加载 CLIP 模型: {MODEL_PATH}")
    processor = CLIPProcessor.from_pretrained(MODEL_PATH)
    tokenizer = CLIPTokenizer.from_pretrained(MODEL_PATH)
    clip_model = CLIPModel.from_pretrained(MODEL_PATH)

    model = CLIPVisionClassifier(clip_model, freeze_vision_layers=20)

    # 加载分类头权重
    classifier_path = os.path.join(MODEL_PATH, "vision_classifier.pt")
    if os.path.exists(classifier_path):
        print(f"[API] 加载分类头权重: vision_classifier.pt")
        model.vision_classifier.load_state_dict(
            torch.load(classifier_path, map_location=device, weights_only=True)
        )
    else:
        # 从检查点加载
        ckpt_files = sorted(
            [f for f in os.listdir(CKPT_DIR) if f.startswith("checkpoint_epoch_") and f.endswith(".pt")]
        )
        if ckpt_files:
            latest_ckpt = ckpt_files[-1]
            ckpt_path = os.path.join(CKPT_DIR, latest_ckpt)
            print(f"[API] 加载检查点: {latest_ckpt}")
            checkpoint = torch.load(ckpt_path, map_location=device, weights_only=False)
            model.load_state_dict(checkpoint["model_state_dict"])

    model = model.to(device)
    model.eval()

    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[API] 模型加载完成: {total_params / 1e6:.1f}M 参数")
    print(f"[API] 文本提示策略已启用: {len(TextPromptStrategy.REAL_PROMPTS)} 真实 + {len(TextPromptStrategy.FAKE_PROMPTS)} 伪造")


def generate_attention_heatmap(image, model, processor, device):
    """生成注意力热力图
    
    使用输入梯度显著图（Input Gradient Saliency Map）生成模型关注区域的可视化。
    通过计算输出对输入图像的梯度，得到每个像素对分类结果的影响程度。
    这种方法对Vision Transformer更加稳定可靠。
    
    Args:
        image: PIL Image对象
        model: CLIP视觉分类模型
        processor: CLIP图像处理器
        device: 计算设备
        
    Returns:
        str: 热力图的Base64编码字符串
    """
    from matplotlib import cm
    
    # 准备输入，需要梯度
    pixel_values = processor(images=[image], return_tensors="pt")["pixel_values"]
    pixel_values = pixel_values.to(device)
    pixel_values.requires_grad_(True)
    
    # 前向传播
    vision_outputs = model.clip.vision_model(pixel_values=pixel_values)
    image_features = vision_outputs.pooler_output
    image_features = model.clip.visual_projection(image_features)
    image_features = F.normalize(image_features, dim=-1)
    
    # 获取分类器输出
    logits = model.vision_classifier(image_features)
    probs = F.softmax(logits, dim=-1)
    
    # 获取预测类别
    predicted_class = torch.argmax(probs, dim=1).item()
    target_score = probs[0][predicted_class]
    
    # 反向传播计算输入梯度
    model.zero_grad()
    target_score.backward()
    
    # 获取输入图像的梯度 [1, 3, H, W]
    input_grads = pixel_values.grad  # [1, 3, 224, 224]
    
    # 计算梯度的绝对值并取通道平均，得到显著图
    saliency_map = input_grads.abs().mean(dim=1)  # [1, 224, 224]
    saliency_map = saliency_map.squeeze(0).detach().cpu().numpy()  # [224, 224]
    
    # 应用高斯平滑（可选，使热力图更平滑）
    from scipy.ndimage import gaussian_filter
    saliency_map = gaussian_filter(saliency_map, sigma=3)
    
    # 归一化到[0, 1]
    saliency_map = (saliency_map - saliency_map.min()) / (saliency_map.max() - saliency_map.min() + 1e-8)
    
    # 调整热力图到原始图像尺寸
    from scipy.ndimage import zoom
    saliency_map = zoom(saliency_map, 
                       (image.height / saliency_map.shape[0], image.width / saliency_map.shape[1]), 
                       order=1)
    
    # 再次归一化（缩放后可能改变范围）
    saliency_map = (saliency_map - saliency_map.min()) / (saliency_map.max() - saliency_map.min() + 1e-8)
    
    # 应用颜色映射（jet colormap）
    colormap = cm.get_cmap('jet')
    colored_heatmap = colormap(saliency_map)
    
    # 转换为RGB
    heatmap_rgb = (colored_heatmap[:, :, :3] * 255).astype(np.uint8)
    heatmap_image = Image.fromarray(heatmap_rgb)
    
    # 叠加到原始图像上（alpha混合）
    original_resized = image.resize(heatmap_image.size)
    blended = Image.blend(original_resized, heatmap_image, alpha=0.5)
    
    # 转换为Base64
    buffered = BytesIO()
    blended.save(buffered, format="PNG")
    heatmap_base64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
    
    return heatmap_base64


def detect_with_clip(image):
    """使用纯视觉 CLIP 模型 + 多提示文本引导进行检测
    
    策略：
    1. 使用视觉分类器获取基础预测
    2. 使用多提示文本计算图像-文本相似度
    3. 融合两种信号得到最终结果和增强的置信度
    """
    
    # 准备图像输入
    pixel_values = processor(images=[image], return_tensors="pt")["pixel_values"]
    pixel_values = pixel_values.to(device)
    
    with torch.no_grad():
        # ========== 方法1: 视觉分类器预测 ==========
        vision_logits = model(pixel_values)
        vision_probs = F.softmax(vision_logits, dim=-1)
        
        # ========== 方法2: 多提示文本相似度检测 ==========
        prompts, labels = TextPromptStrategy.get_all_prompts()
        
        # 编码文本提示
        text_inputs = tokenizer(
            text=prompts,
            padding=True,
            truncation=True,
            max_length=77,
            return_tensors="pt"
        ).to(device)
        
        # 获取文本特征
        text_outputs = model.clip.text_model(**text_inputs)
        text_features = model.clip.text_projection(text_outputs.pooler_output)
        text_features = F.normalize(text_features, dim=-1)
        
        # 获取图像特征（从视觉编码器）
        vision_outputs = model.clip.vision_model(pixel_values=pixel_values)
        image_features = vision_outputs.pooler_output
        image_features = model.clip.visual_projection(image_features)
        image_features = F.normalize(image_features, dim=-1)
        
        # 计算图像与所有文本的相似度
        similarity = torch.matmul(image_features, text_features.T)  # [1, num_prompts]
        similarity = similarity.squeeze(0)  # [num_prompts]
        
        # 分别计算与真实/伪造提示的平均相似度
        labels_tensor = torch.tensor(labels, device=device)
        
        real_mask = (labels_tensor == 0)
        fake_mask = (labels_tensor == 1)
        
        real_similarities = similarity[real_mask]
        fake_similarities = similarity[fake_mask]
        
        avg_real_sim = real_similarities.mean().item()
        avg_fake_sim = fake_similarities.mean().item()
        
        # 将相似度转换为概率（使用 softmax）
        sim_scores = torch.tensor([avg_real_sim, avg_fake_sim], device=device)
        text_probs = F.softmax(sim_scores * 10, dim=0)  # 温度缩放增强区分度
        
        # ========== 融合两种方法的预测 ==========
        alpha = 0.6  # 视觉分类器权重
        beta = 0.4   # 文本相似度权重
        
        fused_probs = alpha * vision_probs + beta * text_probs.unsqueeze(0)
        
        fake_prob = fused_probs[0][1].item()
        real_prob = fused_probs[0][0].item()
        
        is_fake = fake_prob > real_prob
        confidence = max(real_prob, fake_prob)
        
        # 计算置信度增强因子（基于两种方法的一致性）
        vision_decision = 1 if vision_probs[0][1] > vision_probs[0][0] else 0
        text_decision = 1 if text_probs[1] > text_probs[0] else 0
        
        if vision_decision == text_decision:
            # 两种方法一致，提升置信度
            confidence = min(confidence * 1.15, 0.99)
        else:
            # 两种方法不一致，降低置信度并标记为不确定
            confidence = max(confidence * 0.85, 0.5)
    
    # 生成检测结果消息
    if is_fake:
        if confidence > 0.85:
            msg = "高度疑似伪造人脸，检测到明显的数字篡改痕迹"
        elif confidence > 0.7:
            msg = "可能为伪造人脸，存在部分异常特征"
        elif confidence > 0.6:
            msg = "疑似伪造人脸，建议进一步人工审核"
        else:
            msg = "低置信度检测结果，建议人工复核"
    else:
        if confidence > 0.85:
            msg = "检测到真实人脸，特征自然一致"
        elif confidence > 0.7:
            msg = "基本判定为真实人脸"
        elif confidence > 0.6:
            msg = "倾向于真实人脸，特征较为自然"
        else:
            msg = "低置信度检测结果，建议人工复核"

    return {
        "isFake": is_fake,
        "confidence": round(confidence, 4),
        "resultMessage": msg,
        "details": {
            "visionConfidence": round(max(vision_probs[0][0].item(), vision_probs[0][1].item()), 4),
            "textSimilarity": {
                "realScore": round(avg_real_sim, 4),
                "fakeScore": round(avg_fake_sim, 4),
            },
            "methodAgreement": vision_decision == text_decision
        }
    }


# ============================================================
# 异步检测任务
# ============================================================


def run_detection_task(task_id):
    """后台执行检测任务"""
    try:
        task = tasks.get(task_id)
        if not task:
            return

        task["status"] = "PROCESSING"

        image_base64 = task.get("originalImageBase64", "")
        if not image_base64:
            task["status"] = "FAILED"
            task["resultMessage"] = "无图像数据"
            return

        try:
            image_data = base64.b64decode(image_base64)
            image = Image.open(BytesIO(image_data)).convert("RGB")
        except Exception as e:
            task["status"] = "FAILED"
            task["resultMessage"] = f"图像解码失败: {str(e)}"
            return

        start_time = time.time()
        result = detect_with_clip(image)
        processing_time = int((time.time() - start_time) * 1000)

        print(f"[API] 检测完成，开始生成热力图...")
        
        # 生成注意力热力图
        try:
            heatmap_start = time.time()
            print(f"[API] 调用 generate_attention_heatmap 函数...")
            heatmap_base64 = generate_attention_heatmap(image, model, processor, device)
            heatmap_time = int((time.time() - heatmap_start) * 1000)
            print(f"[API] 热力图生成成功! 耗时: {heatmap_time}ms, 数据长度: {len(heatmap_base64) if heatmap_base64 else 0}")
        except Exception as e:
            import traceback
            print(f"[API] 热力图生成失败: {str(e)}")
            print(f"[API] 错误详情: {traceback.format_exc()}")
            heatmap_base64 = None

        task.update(result)
        task["status"] = "COMPLETED"
        task["processingTime"] = processing_time
        
        # 添加热力图数据
        if heatmap_base64:
            task["heatmapBase64"] = heatmap_base64
        
        # 确保原始图片数据存在
        if not task.get("originalImageBase64"):
            task["originalImageBase64"] = image_base64

        print(f"[API] 任务完成: {task_id}, 结果: {'伪脸' if result['isFake'] else '真实'}, "
              f"置信度: {result['confidence']:.4f}")

    except Exception as e:
        task = tasks.get(task_id)
        if task:
            task["status"] = "FAILED"
            task["resultMessage"] = f"检测异常: {str(e)}"


# ============================================================
# API 接口
# ============================================================


@app.route("/api/v1/detect/upload", methods=["POST"])
def upload_and_detect():
    """上传图片进行伪脸检测"""
    if "file" not in request.files:
        return jsonify({"code": 400, "message": "请上传图片文件"}), 400

    file = request.files["file"]

    try:
        bytes_data = file.read()
        image_base64 = base64.b64encode(bytes_data).decode("utf-8")

        task_id = uuid.uuid4().hex[:24]

        task = {
            "taskId": task_id,
            "status": "PENDING",
            "originalImageBase64": image_base64,
            "detectTime": datetime.now().isoformat(),
            "fileName": file.filename or "unknown.jpg",
        }

        with history_lock:
            tasks[task_id] = task

        thread = threading.Thread(target=run_detection_task, args=(task_id,), daemon=True)
        thread.start()

        return jsonify({
            "code": 200,
            "message": "检测任务已创建",
            "data": {
                "taskId": task_id,
                "status": "PENDING",
                "detectTime": task["detectTime"]
            }
        })

    except Exception as e:
        return jsonify({"code": 500, "message": f"处理失败: {str(e)}"}), 500


@app.route("/api/v1/detect/detect", methods=["POST"])
def detect_by_base64():
    """Base64 图片检测"""
    data = request.get_json(silent=True) or {}

    image_base64 = data.get("imageBase64", "")
    if not image_base64:
        return jsonify({"code": 400, "message": "请提供图片Base64数据"}), 400

    task_id = uuid.uuid4().hex[:24]

    task = {
        "taskId": task_id,
        "status": "PENDING",
        "originalImageBase64": image_base64,
        "detectTime": datetime.now().isoformat(),
        "fileName": data.get("fileName", "uploaded_image.jpg"),
    }

    with history_lock:
        tasks[task_id] = task

    thread = threading.Thread(target=run_detection_task, args=(task_id,), daemon=True)
    thread.start()

    return jsonify({
        "code": 200,
        "message": "检测任务已创建",
        "data": {
            "taskId": task_id,
            "status": "PENDING",
            "detectTime": task["detectTime"]
        }
    })


@app.route("/api/v1/detect/result/<task_id>", methods=["GET"])
def get_result(task_id):
    """查询检测结果"""
    with history_lock:
        task = tasks.get(task_id)

    if not task:
        return jsonify({"code": 404, "message": "未找到该检测任务"}), 404

    response_data = {
        "taskId": task.get("taskId"),
        "isFake": task.get("isFake"),
        "confidence": task.get("confidence"),
        "resultMessage": task.get("resultMessage"),
        "status": task.get("status"),
        "detectTime": task.get("detectTime"),
        "processingTime": task.get("processingTime"),
        "hasImage": bool(task.get("originalImageBase64")),
        "heatmapBase64": task.get("heatmapBase64"),
        "originalImageBase64": task.get("originalImageBase64")
    }

    return jsonify({"code": 200, "message": "success", "data": response_data})


@app.route("/api/v1/detect/image/<task_id>", methods=["GET"])
def get_result_image(task_id):
    """获取检测结果的原始图片"""
    with history_lock:
        task = tasks.get(task_id)

    if not task:
        return jsonify({"code": 404, "message": "未找到该检测任务"}), 404

    image_base64 = task.get("originalImageBase64", "")
    if not image_base64:
        return jsonify({"code": 404, "message": "无图片数据"}), 404

    image_data = base64.b64decode(image_base64)
    return send_file(
        BytesIO(image_data),
        mimetype="image/jpeg",
        as_attachment=False,
        download_name=f"{task.get('fileName', 'image')}.jpg"
    )


@app.route("/api/v1/detect/history", methods=["GET"])
def get_history():
    """获取检测历史记录"""
    page = request.args.get("page", 0, type=int)
    size = request.args.get("size", 10, type=int)

    with history_lock:
        all_tasks = list(tasks.values())

    completed = [t for t in all_tasks if t.get("status") == "COMPLETED"]
    completed.sort(key=lambda x: x.get("detectTime", ""), reverse=True)

    from_idx = page * size
    to_idx = min(from_idx + size, len(completed))
    page_tasks = completed[from_idx:to_idx]

    for t in page_tasks:
        t.pop("originalImageBase64", None)

    return jsonify({
        "code": 200,
        "message": "success",
        "data": page_tasks
    })


@app.route("/api/v1/detect/cancel/<task_id>", methods=["POST"])
def cancel_task(task_id):
    """取消检测任务"""
    with history_lock:
        task = tasks.get(task_id)

    if not task:
        return jsonify({"code": 404, "message": "无法取消该任务"}), 404

    status = task.get("status", "")
    if status in ("PENDING", "PROCESSING"):
        task["status"] = "CANCELLED"
        return jsonify({"code": 200, "message": "任务已取消", "data": None})

    return jsonify({"code": 400, "message": "无法取消该任务"}), 400


@app.route("/api/health", methods=["GET"])
def health_check():
    """健康检查接口"""
    return jsonify({
        "code": 200,
        "message": "CLIP Deepfake Detection API v3 (Multi-Prompt Enhanced)",
        "data": {
            "service": "clip-detection-api",
            "version": "3.0.0",
            "modelLoaded": model is not None,
            "device": str(device) if device else "not initialized",
            "modelType": "vision + text-prompt-enhanced",
            "promptStrategy": {
                "realPrompts": len(TextPromptStrategy.REAL_PROMPTS),
                "fakePrompts": len(TextPromptStrategy.FAKE_PROMPTS)
            },
            "activeTasks": sum(1 for t in tasks.values() if t.get("status") in ("PENDING", "PROCESSING")),
            "totalTasks": len(tasks)
        }
    })


# ============================================================
# 主函数
# ============================================================


def main():
    global MODEL_PATH, CKPT_DIR

    parser = argparse.ArgumentParser(description="CLIP 伪脸检测 API 服务 v2")
    parser.add_argument("--port", type=int, default=5000, help="服务端口")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="监听地址")
    parser.add_argument("--model", type=str, default=MODEL_PATH, help="模型路径")
    args = parser.parse_args()

    MODEL_PATH = args.model
    CKPT_DIR = os.path.dirname(MODEL_PATH)

    print("=" * 60)
    print("  CLIP 伪脸检测 API 服务 v3 (多提示文本增强)")
    print("=" * 60)
    print(f"  监听地址: http://{args.host}:{args.port}")
    print(f"  模型路径: {args.model}")
    print()

    load_model()

    print()
    print(f"{'='*60}")
    print(f"  服务就绪!")
    print(f"{'='*60}")

    app.run(host=args.host, port=args.port, threaded=True)


if __name__ == "__main__":
    main()
