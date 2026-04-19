"""
FFTG 精细化脚本 - 通义千问(Qwen)版本
用于将RAG生成的原始标注进行LLM精细化处理

支持模型:
- qwen-vl-max-latest (推荐, 效果最好)
- qwen-vl-plus (性价比高)
- qwen2.5-vl-72b-instruct (开源版本)
"""

import base64
import cv2
import requests
import os
import json
import time
from collections import defaultdict
import glob
import random
from tqdm import tqdm

# ============================================================
# 配置区域 - 请在这里修改您的API配置
# ============================================================

# 阿里云DashScope API配置
QWEN_CONFIG = {
    "api_key": "sk-dd9ba66203f74c4eb3aa75b36b03718c",  # ← 替换为您的 API Key
    "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "model": "qwen-vl-plus",              # 通义千问 VL Plus 版本（性价比更高）
    "max_tokens": 2000,
}

# 代理设置（根据需要修改）
os.environ["http_proxy"] = ""
os.environ["https_proxy"] = ""

# 数据路径配置
DATA_INPUT_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\data_me\RAG_original"

# 要处理的数据集
METHODS = ["Deepfakes", "Face2Face", "FaceSwap", "NeuralTextures"]

# 每视频采样帧数 (设为None表示处理所有帧)
N_FRAMES = None

# ============================================================
# 核心函数
# ============================================================

def encode_image(image_path):
    """将图片编码为base64"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def call_qwen_api(prompt_text, base64_image_real, base64_image_fake, config):
    """
    调用通义千问API
    Args:
        prompt_text: 提示词
        base64_image_real: 真实图片的base64编码
        base64_image_fake: 伪造图片的base64编码
        config: 模型配置
    Returns:
        API响应内容
    """
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {config['api_key']}"
    }
    
    payload = {
        "model": config["model"],
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt_text},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_real}"}},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image_fake}"}}
                ]
            }
        ],
        "max_tokens": config["max_tokens"],
        "temperature": 0.7
    }
    
    max_retries = 3
    base_delay = 10
    
    for attempt in range(max_retries):
        try:
            response = requests.post(
                f"{config['base_url']}/chat/completions",
                headers=headers,
                json=payload,
                timeout=180
            )
            
            if response.status_code == 200:
                result = response.json()
                if "choices" in result and len(result["choices"]) > 0:
                    return result["choices"][0]["message"]["content"]
                else:
                    print(f"API响应格式异常: {result}")
                    return None
                    
            elif response.status_code == 429:
                delay = base_delay * (2 ** attempt)
                print(f"速率限制，等待 {delay} 秒后重试...")
                time.sleep(delay)
            elif response.status_code == 400:
                print(f"请求参数错误: {response.text}")
                return None
            else:
                print(f"API错误 {response.status_code}: {response.text[:200]}")
                
        except requests.RequestException as e:
            print(f"请求异常 (尝试 {attempt + 1}/{max_retries}): {str(e)[:100]}")
            if attempt < max_retries - 1:
                time.sleep(base_delay * (attempt + 1))
    
    return None


def load_json_data(file_path):
    """加载JSON数据"""
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_json_data(data, file_path):
    """保存JSON数据"""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_video_frames(data_dict, n_frames=None):
    """
    从JSON数据中获取视频帧
    返回: {key: data}
    n_frames: 每视频采样帧数，None表示处理所有帧
    """
    if n_frames is None:
        # 处理所有帧
        selected_frames = {}
        for key, data in data_dict.items():
            if "fake_path" in data:
                selected_frames[key] = data
        return selected_frames
    
    # 原有逻辑：按视频采样n_frames帧
    video_frames = defaultdict(list)
    
    for key, data in data_dict.items():
        if "fake_path" in data:
            video_id = key.split('/')[0]  # 获取视频ID，如 "004_982"
            video_frames[video_id].append((key, data))
    
    selected_frames = {}
    
    for video_id, frames in video_frames.items():
        if len(frames) <= n_frames:
            for key, data in frames:
                selected_frames[key] = data
        else:
            selected = random.sample(frames, n_frames)
            for key, data in selected:
                selected_frames[key] = data
    
    return selected_frames


def convert_path_to_absolute(fake_path, real_path, method_name):
    """
    将JSON中的相对路径转换为绝对路径
    并从视频中提取帧
    """
    fake_path = fake_path.lstrip('/')
    real_path = real_path.lstrip('/')
    
    # 伪造视频路径
    fake_video_name = fake_path.split('/')[1]  # 如 004_982
    fake_video = os.path.join(r"d:\Tools\Trae_workspace\VLFFD-main\archive", fake_path.split('/')[0], f"{fake_video_name}.mp4")
    
    # 真实视频路径 - 注意是嵌套的 FF_original sequences/FF_original sequences/
    real_video_name = real_path.split('/')[1]  # 如 004
    real_video = os.path.join(r"d:\Tools\Trae_workspace\VLFFD-main\archive", "FF_original sequences", "FF_original sequences", f"{real_video_name}.mp4")
    
    return fake_video, real_video


def extract_frame_from_video(video_path, frame_idx, output_folder):
    """从视频中提取指定帧"""
    os.makedirs(output_folder, exist_ok=True)
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    cap.release()
    
    if ret:
        output_path = os.path.join(output_folder, f"frame_{frame_idx}.jpg")
        cv2.imwrite(output_path, frame)
        return output_path
    return None


def build_prompt(description):
    prompt = f'''You are an expert in analyzing facial images and detecting manipulations. I will provide you with two images - one real and one fake, along with initial analysis from a detection system (FFTG). 

The FFTG Detection result is computed by:
1. First computing the difference mask between real and fake images to locate manipulated regions
2. Using facial landmarks to analyze specific regions (eyes, nose, mouth, whole face)
3. Detecting various artifacts in each region:
   - Texture abnormality: Using GLCM (Gray-Level Co-occurrence Matrix) to detect unnatural texture patterns
   - Structural deformation: Using SSIM (Structural Similarity) to detect shape distortions
   - Color inconsistency: Analyzing color distributions in LAB color space
   - Blending artifacts: Detecting unnatural transitions at region boundaries using gradient and frequency analysis

This automatic analysis provides a baseline for identifying manipulated regions and their specific anomalies.

Here are the images and initial FFTG analysis:
[Real Image]
[Fake Image] 
FFTG Detection: {description}
Your task:
1. Analyze and compare the real and fake images.
2. For each forgery type described in the prompt, identify whether it is evident in the fake image.
3. Generate three different detailed captions for both the real and fake images, focusing on providing diverse but accurate descriptions of the visual discrepancies.
4. Make sure the captions are fine-grained, providing as much detail about the visual discrepancies as possible.
5. Create a simulated conversation between a user and an AI (like yourself) about the artificially generated face (image 1). The conversation should:
    - Include 2 to 4 exchanges (question-answer pairs)
    - Be natural, informative, and diverse
    - Start with the user asking about the authenticity of the face
    - Include your responses identifying it as artificially generated and explaining why
    - Cover various aspects of the fake face, such as specific features, overall impression, or potential giveaways
    - Focus solely on the artificially generated face without mentioning comparisons
    - Vary in complexity and depth of questions and answers
The expected output should be in JSON format, structured as follows:


{{
  "real_image_captions": [
    "Detailed description of the real image (caption 1).",
    "Detailed description of the real image (caption 2).",
  ],
  "real_conversation": [
        {{"role": "user", "content": "User's question"}},
        {{"role": "assistant", "content": "AI's response"}},
        ...
    ],
  "fake_image_captions": [
    "Detailed description of the fake image (caption 1), highlighting the differences compared to the real image, with particular emphasis on the forgery regions and forgery types.",
    "Detailed description of the fake image (caption 2), highlighting the differences compared to the real image, with particular emphasis on the forgery regions and forgery types.",
    "Detailed description of the fake image (caption 3), highlighting the differences compared to the real image, with particular emphasis on the forgery regions and forgery types."
  ],
  "fake_conversation": [
        {{"role": "user", "content": "User's question"}},
        {{"role": "assistant", "content": "AI's response"}},
        ...
    ],
}}

Important requirements:
1. EVERY caption MUST start with either "This is a real face." or "This is a fake face." exactly as shown
2. Provide exactly three distinct captions for each fake image and two captions for each real image
4. Use FFTG findings as reference but add your own observations
5. Be specific about visual details but avoid repetition across captions
6. Maintain objective, evidence-based descriptions
7. Focus on visible differences and anomalies
8. Note uncertainty where appropriate

Remember: The exact phrases "This is a real face." or "This is a fake face." are mandatory at the start of each caption.

'''
    return prompt


def convert_path_to_absolute(fake_path, real_path, method_name):
    """
    将JSON中的相对路径转换为绝对路径
    并从视频中提取帧
    """
    fake_path = fake_path.lstrip('/')
    real_path = real_path.lstrip('/')
    
    # 伪造视频路径
    fake_video_name = fake_path.split('/')[1]  # 如 004_982
    fake_video = os.path.join(r"d:\Tools\Trae_workspace\VLFFD-main\archive", fake_path.split('/')[0], f"{fake_video_name}.mp4")
    
    # 真实视频路径 - 注意是嵌套的 FF_original sequences/FF_original sequences/
    real_video_name = real_path.split('/')[1]  # 如 004
    real_video = os.path.join(r"d:\Tools\Trae_workspace\VLFFD-main\archive", "FF_original sequences", "FF_original sequences", f"{real_video_name}.mp4")
    
    return fake_video, real_video


def extract_frame_from_video(video_path, frame_idx, output_folder):
    """从视频中提取指定帧"""
    os.makedirs(output_folder, exist_ok=True)
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
    ret, frame = cap.read()
    cap.release()
    
    if ret:
        output_path = os.path.join(output_folder, f"frame_{frame_idx}.jpg")
        cv2.imwrite(output_path, frame)
        return output_path
    return None


def process_method(method_name, input_dir, config, n_frames=3):
    """
    处理单个伪造方法的数据 - 原地更新原JSON文件的llm_result字段
    """
    input_file = os.path.join(input_dir, f"FFTG_{method_name}.json")
    
    print(f"\n{'='*60}")
    print(f"处理方法: {method_name}")
    print(f"输入/输出文件: {input_file}")
    print(f"{'='*60}")
    
    # 加载数据
    data = load_json_data(input_file)
    if not data:
        print(f"警告: 找不到输入文件 {input_file}, 跳过")
        return 0
    
    # 获取要处理的帧
    frames_to_process = get_video_frames(data, n_frames)
    print(f"待处理帧数: {len(frames_to_process)}")
    
    # 统计已处理的数量（已有llm_result的）
    already_processed = sum(1 for k, v in frames_to_process.items() if v.get("llm_result", ""))
    print(f"已完成: {already_processed}")
    
    # 统计
    success_count = 0
    fail_count = 0
    
    # 处理每一帧
    for key, frame_data in tqdm(frames_to_process.items(), desc=f"[{method_name}] 处理中"):
        # 跳过已有llm_result的
        if frame_data.get("llm_result", ""):
            continue
        
        fake_path = frame_data.get("fake_path", "")
        real_path = frame_data.get("real_path", "")
        description = frame_data.get("description", "")
        
        if not fake_path or not real_path:
            fail_count += 1
            continue
        
        # 获取帧索引
        try:
            frame_idx = int(key.split('/')[-1].replace('.jpg', ''))
        except:
            frame_idx = 0
        
        # 转换为视频路径
        fake_video, real_video = convert_path_to_absolute(fake_path, real_path, method_name)
        
        # 检查视频文件是否存在
        if not os.path.exists(fake_video):
            print(f"警告: 伪造视频不存在: {fake_video}")
            fail_count += 1
            continue
        if not os.path.exists(real_video):
            print(f"警告: 真实视频不存在: {real_video}")
            fail_count += 1
            continue
        
        # 创建临时帧提取目录
        temp_dir = os.path.join(r"D:\Tools\Trae_workspace\VLFFD-main\data_me\temp_frames", method_name, key.split('/')[1])
        
        try:
            # 从视频提取帧
            fake_frame = extract_frame_from_video(fake_video, frame_idx, temp_dir)
            real_frame = extract_frame_from_video(real_video, frame_idx, temp_dir)
            
            if not fake_frame or not real_frame:
                print(f"警告: 提取帧失败: {key}")
                fail_count += 1
                continue
            
            # 编码图片
            base64_fake = encode_image(fake_frame)
            base64_real = encode_image(real_frame)
            
            # 构建提示词
            prompt = build_prompt(description)
            
            # 调用API
            result = call_qwen_api(prompt, base64_real, base64_fake, config)
            
            if result:
                # 原地更新原JSON数据的llm_result字段
                data[key]["llm_result"] = result
                success_count += 1
                
                # 实时保存到原文件
                save_json_data(data, input_file)
                
                print(f"[OK] {key}: 处理成功")
            else:
                fail_count += 1
                print(f"[FAIL] {key}: API调用失败")
                
        except Exception as e:
            fail_count += 1
            print(f"[FAIL] {key}: 异常 - {str(e)[:50]}")
        
        # 避免API过载
        time.sleep(1)
    
    print(f"\n[{method_name}] 完成: 成功={success_count}, 失败={fail_count}")
    print(f"结果已更新到: {input_file}")
    
    return success_count


def main():
    """主函数"""
    print("="*60)
    print("FFTG 精细化处理 - 通义千问版本")
    print("="*60)
    print(f"模型: {QWEN_CONFIG['model']}")
    print(f"API: {QWEN_CONFIG['base_url']}")
    print(f"输入目录: {DATA_INPUT_DIR}")
    print("="*60)
    
    # 检查API Key
    if QWEN_CONFIG["api_key"] == "your-dashscope-api-key-here":
        print("\n⚠️ 错误: 请先在脚本中配置您的通义千问API Key!")
        print("修改位置: QWEN_CONFIG['api_key']")
        return
    
    total_success = 0
    
    # 逐个处理每个方法
    for method in METHODS:
        success = process_method(
            method, 
            DATA_INPUT_DIR, 
            QWEN_CONFIG,
            N_FRAMES
        )
        total_success += success
    
    print("\n" + "="*60)
    print("所有处理完成!")
    print(f"总成功处理: {total_success} 条")
    print(f"结果保存在: {DATA_INPUT_DIR}")
    print("="*60)


if __name__ == "__main__":
    main()
