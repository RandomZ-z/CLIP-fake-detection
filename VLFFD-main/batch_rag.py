"""
多伪造方法RAG (Raw Annotation Generator) 批处理脚本
支持同时处理 Face2Face、FaceSwap、NeuralTextures 等多种伪造方法

数据集结构:
- 伪造视频: archive/{method}_manipulated_sequences/XXX_YYY.mp4
- 原始视频: archive/FF_original sequences/XXX.mp4
"""

import cv2
import numpy as np
import dlib
import os
import json
import random
from tqdm import tqdm
from glob import glob
from skimage.metrics import structural_similarity
from skimage import feature
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict
from scipy.ndimage import binary_dilation


# 常量定义
PREDICTOR_PATH = "shape_predictor_68_face_landmarks.dat"

# 人脸关键点定义
FACE_POINTS = list(range(17, 68))
MOUTH_POINTS = list(range(48, 61))
RIGHT_BROW_POINTS = list(range(17, 22))
LEFT_BROW_POINTS = list(range(22, 27))
BROW_POINTS = RIGHT_BROW_POINTS + LEFT_BROW_POINTS
RIGHT_EYE_POINTS = list(range(36, 42))
LEFT_EYE_POINTS = list(range(42, 48))
EYE_POINTS = RIGHT_EYE_POINTS + LEFT_EYE_POINTS
NOSE_POINTS = list(range(27, 35))
JAW_POINTS = list(range(0, 17))


def dist(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
    """计算两点之间的欧氏距离"""
    return np.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)


class BlendingDetector:
    """边界融合伪影检测器"""
    
    def __init__(self):
        self.gradient_threshold = 0.5
        self.edge_threshold = 0.4
        self.boundary_width = 10

    def get_boundary_region(self, mask: np.ndarray, width: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """
        获取mask的内外边界区域
        Args:
            mask: 输入mask
            width: 边界宽度
        Returns:
            inner_boundary: 内边界区域
            outer_boundary: 外边界区域
        """
        binary_mask = (mask > 0).astype(np.uint8)
        
        kernel = np.ones((3,3), np.uint8)
        inner_mask = cv2.erode(binary_mask, kernel, iterations=width)
        outer_mask = cv2.dilate(binary_mask, kernel, iterations=width)
        
        inner_boundary = binary_mask - inner_mask
        outer_boundary = outer_mask - binary_mask
        
        return inner_boundary, outer_boundary

    def detect_edge_artifacts(self, image: np.ndarray, mask: np.ndarray) -> float:
        """检测边界处的边缘伪影"""
        if len(image.shape) == 3:
            gray_image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray_image = image
            
        if len(mask.shape) == 3:
            mask = mask[..., 0]
            
        inner_boundary, outer_boundary = self.get_boundary_region(mask, self.boundary_width)
        total_boundary = inner_boundary + outer_boundary
        
        edges = cv2.Canny(gray_image, 100, 200)
        boundary_edges = edges * total_boundary
        
        edge_density = np.sum(boundary_edges) / (np.sum(total_boundary) + 1e-6)
        return edge_density

    def detect_gradient_discontinuity(self, image: np.ndarray, mask: np.ndarray) -> float:
        """检测边界处的梯度不连续性"""
        if len(image.shape) == 3:
            gray_image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray_image = image
            
        if len(mask.shape) == 3:
            mask = mask[..., 0]
            
        inner_boundary, outer_boundary = self.get_boundary_region(mask, self.boundary_width)
        
        sobelx = cv2.Sobel(gray_image, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray_image, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(sobelx**2 + sobely**2)
        
        inner_gradient = np.mean(gradient_magnitude[inner_boundary > 0])
        outer_gradient = np.mean(gradient_magnitude[outer_boundary > 0])
        
        gradient_diff = abs(inner_gradient - outer_gradient) / (outer_gradient + 1e-6)
        return gradient_diff

    def detect_frequency_artifacts(self, image: np.ndarray, mask: np.ndarray) -> float:
        """检测边界处的频率特征"""
        if len(image.shape) == 3:
            gray_image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray_image = image
            
        if len(mask.shape) == 3:
            mask = mask[..., 0]
            
        inner_boundary, outer_boundary = self.get_boundary_region(mask, self.boundary_width)
        total_boundary = inner_boundary + outer_boundary
        
        boundary_image = gray_image * total_boundary
        dct = cv2.dct(np.float32(boundary_image))
        
        h, w = dct.shape
        high_freq = dct[h//2:, w//2:]
        low_freq = dct[:h//2, :w//2]
        
        freq_ratio = np.sum(np.abs(high_freq)) / (np.sum(np.abs(low_freq)) + 1e-6)
        return freq_ratio

    def detect_blending_artifacts(self, image: np.ndarray, mask: np.ndarray) -> Tuple[bool, List[str]]:
        """综合检测blending artifacts"""
        evidence = []
        
        gradient_score = self.detect_gradient_discontinuity(image, mask)
        if gradient_score > self.gradient_threshold:
            evidence.append("sharp changes in image gradients at the boundaries")
        
        edge_score = self.detect_edge_artifacts(image, mask)
        if edge_score > self.edge_threshold:
            evidence.append("unnatural edge patterns")
        
        freq_score = self.detect_frequency_artifacts(image, mask)
        if freq_score > 0.5:
            evidence.append("unusual frequency patterns at the boundaries")
        
        has_artifacts = len(evidence) >= 2
        
        return has_artifacts, evidence


@dataclass
class ForgeryFeatures:
    """伪造特征定义常量"""
    BLUR = "blurry"
    NOISE = "noisy"
    ARTIFACT = "has digital artifacts"
    COLOR_MISMATCH = "has inconsistent colors"
    SKIN_TONE = "has unnatural skin tone"
    LIGHTING = "has inconsistent lighting"
    DEFORMATION = "is deformed"
    ASYMMETRIC = "is asymmetric"
    PROPORTION = "has unnatural proportions"
    TEXTURE_LOSS = "lacks natural texture"
    TEXTURE_ARTIFACTS = "has unnatural texture"
    BLENDING = "has visible blending artifacts"
    BOUNDARY = "has unnatural boundaries"


class ForgeryDetector:
    """伪造特征检测器"""
    
    def __init__(self):
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor(PREDICTOR_PATH)
        self.blending_detector = BlendingDetector()
        self.mask_threshold = 55
        
        # 阈值设置
        self.BLUR_THRESHOLD = 100
        self.COLOR_THRESHOLD = 2.0
        self.TEXTURE_THRESHOLD = 0.7
        self.STRUCTURE_THRESHOLD = 0.97
        
    def get_landmarks(self, image):
        """获取人脸68点关键点"""
        rects = self.detector(image, 1)
        if len(rects) == 0:
            return []
        
        landmarks_list = []
        for rect in rects:
            points = self.predictor(image, rect).parts()
            landmarks = np.array([[p.x, p.y] for p in points])
            landmarks_list.append(landmarks)
        return landmarks_list

    def generate_mask_from_diff(self, real_image: np.ndarray, fake_image: np.ndarray) -> np.ndarray:
        """通过图像差异生成伪造区域mask"""
        if real_image.shape != fake_image.shape:
            diff_h = real_image.shape[0] - fake_image.shape[0]
            diff_w = real_image.shape[1] - fake_image.shape[1]
            
            if diff_h > 0:
                m = diff_h // 2
                real_image = real_image[m:-m,:]
            elif diff_h < 0:
                m = -diff_h // 2
                fake_image = fake_image[m:-m,:]
                
            if diff_w > 0:
                m = diff_w // 2
                real_image = real_image[:,m:-m]
            elif diff_w < 0:
                m = -diff_w // 2
                fake_image = fake_image[:,m:-m]
        
        try:
            _, diff = structural_similarity(
                real_image, 
                fake_image, 
                multichannel=True,
                channel_axis=2,
                full=True
            )
            
            diff = 1 - diff
            mask = (diff * 255).astype(np.uint8)
            mask = cv2.cvtColor(mask, cv2.COLOR_BGR2GRAY)
            
        except Exception as e:
            # 如果SSIM计算失败（如图像太小），使用简单的像素差异作为mask
            print(f"  SSIM计算失败，使用简单差异: {str(e)[:50]}")
            diff = np.mean(np.abs(real_image.astype(float) - fake_image.astype(float)), axis=2)
            mask = ((diff / (diff.max() + 1e-6)) * 255).astype(np.uint8)
        
        return mask
    
    def detect_blur(self, real_part: np.ndarray, fake_part: np.ndarray) -> bool:
        """检测模糊程度差异"""
        real_var = cv2.Laplacian(real_part, cv2.CV_64F).var()
        fake_var = cv2.Laplacian(fake_part, cv2.CV_64F).var()
        return (real_var > fake_var) and (real_var - fake_var) > self.BLUR_THRESHOLD
    
    def detect_color_inconsistency(self, real_part: np.ndarray, fake_part: np.ndarray) -> float:
        """检测颜色不一致性"""
        real_lab = cv2.cvtColor(real_part, cv2.COLOR_RGB2LAB)
        fake_lab = cv2.cvtColor(fake_part, cv2.COLOR_RGB2LAB)
        
        real_mean = np.mean(real_lab, axis=(0,1))
        fake_mean = np.mean(fake_lab, axis=(0,1))
        real_std = np.std(real_lab, axis=(0,1))
        fake_std = np.std(fake_lab, axis=(0,1))
        
        mean_diff = np.mean(np.abs(real_mean - fake_mean))
        std_diff = np.mean(np.abs(real_std - fake_std))
        
        return (mean_diff + std_diff) / 2

    def detect_texture_anomaly(self, real_part: np.ndarray, fake_part: np.ndarray) -> bool:
        """检测纹理异常"""
        def get_glcm_features(img):
            gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
            glcm = feature.graycomatrix(gray, [1], [0], 256, symmetric=True, normed=True)
            contrast = feature.graycoprops(glcm, 'contrast')[0, 0]
            return contrast
        
        real_contrast = get_glcm_features(real_part)
        fake_contrast = get_glcm_features(fake_part)
        return abs(real_contrast - fake_contrast) > self.TEXTURE_THRESHOLD

    def detect_structural_deformation(self, real_part: np.ndarray, fake_part: np.ndarray) -> bool:
        """检测结构变形"""
        try:
            ssim = structural_similarity(
                real_part, fake_part, multichannel=True, channel_axis=2, data_range=255
            )
            return ssim < self.STRUCTURE_THRESHOLD
        except:
            return False
    
    def get_five_key(self, landmarks_68):
        """获取五个关键面部点（双眼、鼻尖、嘴角）"""
        leye_center = (landmarks_68[36] + landmarks_68[39])*0.5
        reye_center = (landmarks_68[42] + landmarks_68[45])*0.5
        nose = landmarks_68[33]
        lmouth = landmarks_68[48]
        rmouth = landmarks_68[54]
        leye_left = landmarks_68[36]
        leye_right = landmarks_68[39]
        reye_left = landmarks_68[42]
        reye_right = landmarks_68[45]
        out = [tuple(x.astype('int32')) for x in [
            leye_center,reye_center,nose,lmouth,rmouth,
            leye_left,leye_right,reye_left,reye_right
        ]]
        return out

    def remove_eyes(self, image, landmarks, opt):
        """提取眼睛区域的mask"""
        if opt == 'l':
            (x1, y1), (x2, y2) = landmarks[5:7]
        elif opt == 'r':
            (x1, y1), (x2, y2) = landmarks[7:9]
        elif opt == 'b':
            (x1, y1), (x2, y2) = landmarks[:2]
        else:
            print('wrong region')
            
        mask = np.zeros_like(image[..., 0])
        line = cv2.line(mask, (x1, y1), (x2, y2), color=(1), thickness=2)
        w = dist((x1, y1), (x2, y2))
        dilation = int(w // 4)
        if opt != 'b':
            dilation *= 4
        line = binary_dilation(line, iterations=dilation)
        return line

    def remove_face(self, image, landmarks):
        """提取全脸区域的mask"""
        mask = np.zeros_like(image[..., 0])
        points = cv2.convexHull(landmarks[FACE_POINTS])
        line = cv2.fillConvexPoly(mask, points, color=(1, 1, 1))
        return line

    def remove_nose(self, image, landmarks):
        """提取鼻子区域的mask"""
        (x1, y1), (x2, y2) = landmarks[:2]
        x3, y3 = landmarks[2]
        mask = np.zeros_like(image[..., 0])
        x4 = int((x1 + x2) / 2)
        y4 = int((y1 + y2) / 2)
        line = cv2.line(mask, (x3, y3), (x4, y4), color=(1), thickness=2)
        w = dist((x1, y1), (x2, y2))
        dilation = int(w // 4)
        line = binary_dilation(line, iterations=dilation)
        return line

    def remove_mouth(self, image, landmarks):
        """提取嘴巴区域的mask"""
        (x1, y1), (x2, y2) = landmarks[3:5]
        mask = np.zeros_like(image[..., 0])
        line = cv2.line(mask, (x1, y1), (x2, y2), color=(1), thickness=2)
        w = dist((x1, y1), (x2, y2))
        dilation = int(w // 3)
        line = binary_dilation(line, iterations=dilation)
        return line

    def extract_region(self, image: np.ndarray, landmarks: np.ndarray, 
                      forgery_mask: np.ndarray, region: str) -> Tuple[np.ndarray, bool]:
        """
        基于mask提取特定面部区域
        """
        five_key = self.get_five_key(landmarks)
        
        if region == "face":
            region_mask = self.remove_face(image, landmarks)
        elif region == "eyes":
            region_mask = self.remove_eyes(image, five_key, 'b')
        elif region == "nose":
            region_mask = self.remove_nose(image, five_key)
        elif region == "mouth":
            region_mask = self.remove_mouth(image, five_key)
        else:
            raise ValueError(f"Unknown region: {region}")
        
        area = np.count_nonzero(region_mask)
        if forgery_mask.shape != region_mask.shape:
            forgery_mask = cv2.resize(forgery_mask, region_mask.shape[::-1])
        process_mask = region_mask * forgery_mask
        avg_forgery = np.sum(process_mask) / area
        
        is_forged = avg_forgery > self.mask_threshold
        
        extracted_region = image * np.expand_dims(region_mask, -1)
        
        return extracted_region, is_forged


class ForgeryDescriptionGenerator:
    """伪造描述文本生成器"""
    
    def __init__(self, detector: ForgeryDetector):
        self.detector = detector
        
    def analyze_region(self, real_region: np.ndarray, fake_region: np.ndarray, 
                      region: str, fake_image) -> Tuple[List[str], List[str]]:
        """分析特定区域的伪造特征"""
        features = []
        reasons = []
        
        if self.detector.detect_blur(real_region, fake_region):
            features.append(ForgeryFeatures.BLUR)
            reasons.append(f"the {region} appears blurry compared to natural faces")
            
        color_score = self.detector.detect_color_inconsistency(real_region, fake_region)
        if color_score > self.detector.COLOR_THRESHOLD:
            features.append(ForgeryFeatures.COLOR_MISMATCH)
            reasons.append(f"the {region} shows unnatural color variations")
            
        if self.detector.detect_texture_anomaly(real_region, fake_region):
            features.append(ForgeryFeatures.TEXTURE_ARTIFACTS)
            reasons.append(f"the {region} exhibits unusual texture patterns")
            
        if self.detector.detect_structural_deformation(real_region, fake_region):
            features.append(ForgeryFeatures.DEFORMATION)
            reasons.append(f"the {region} appears structurally distorted")

        has_artifacts, evidence = self.detector.blending_detector.detect_blending_artifacts(fake_image,fake_region)
        if has_artifacts:
            features.append(ForgeryFeatures.BLENDING)
            evidence_text = ", ".join(evidence)
            reasons.append(f"the {region} shows blending artifacts characterized by {evidence_text}")
            
        return features, reasons
    
    def generate_description(self, features: List[str], reasons: List[str], region: str) -> str:
        """生成描述文本"""
        description = "This image appears to be manipulated. "
        
        if region == "face":
            feature_desc = f"The entire face "
        else:
            feature_desc = f"The {region} region "
            
        if reasons:
            feature_desc += "shows "
            for i, reason in enumerate(reasons):
                if i == len(reasons) - 1:
                    feature_desc += f"{reason}."
                else:
                    feature_desc += f"{reason}, and "
        
        description += feature_desc
        return description
    
    def validate_description(self, description: str) -> bool:
        """验证描述质量"""
        required_elements = ["manipulated", "appears", "region"]
        return all(element in description.lower() for element in required_elements)


class MultiMethodRAGProcessor:
    """多伪造方法RAG处理器"""
    
    def __init__(self, original_video_dir: str, output_base_dir: str):
        """
        初始化RAG处理器
        Args:
            original_video_dir: 原始视频目录（所有方法共用）
            output_base_dir: 输出结果基础目录
        """
        self.original_video_dir = original_video_dir
        self.output_base_dir = output_base_dir
        self.detector = ForgeryDetector()
        self.generator = ForgeryDescriptionGenerator(self.detector)
        
        # 创建输出目录
        os.makedirs(output_base_dir, exist_ok=True)

    def extract_frames_randomly(self, video_path: str, output_folder: str, 
                                  num_frames: int = 3) -> List[Tuple[int, str]]:
        """
        从视频中**随机**采样指定数量的帧
        Args:
            video_path: 视频文件路径
            output_folder: 输出文件夹
            num_frames: 要提取的帧数
        Returns:
            列表 of (帧号, 帧路径)
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"无法打开视频: {video_path}")
            return []
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_paths = []
        
        # 随机选择帧索引
        if num_frames >= total_frames:
            indices = range(total_frames)
        else:
            # 随机采样（不重复）
            indices = sorted(random.sample(range(total_frames), num_frames))
        
        for frame_idx in indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if ret:
                # 使用实际帧号作为文件名
                frame_name = f"{frame_idx}.jpg"
                frame_path = os.path.join(output_folder, frame_name)
                cv2.imwrite(frame_path, frame)
                frame_paths.append((frame_idx, frame_path))
        
        cap.release()
        return frame_paths

    def get_original_video_path(self, fake_video_name: str) -> Optional[str]:
        """
        根据伪造视频名获取对应的原始视频路径
        如: 004_982.mp4 -> 004.mp4
        """
        base_id = fake_video_name.split('_')[0]
        original_name = f"{base_id}.mp4"
        
        possible_paths = [
            os.path.join(self.original_video_dir, original_name),
            os.path.join(self.original_video_dir, "FF_original sequences", original_name),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None

    def process_image_pair(self, fake_path: str, real_path: str) -> dict:
        """处理一对图片并生成描述"""
        fake_image = cv2.imread(fake_path)
        real_image = cv2.imread(real_path)
        
        if fake_image is None or real_image is None:
            return {"error": f"无法读取图片: fake={fake_path}, real={real_path}", "description": ""}
        
        # 确保尺寸一致
        if real_image.shape != fake_image.shape:
            real_image = cv2.resize(real_image, (fake_image.shape[1], fake_image.shape[0]))
        
        # 生成差异mask
        mask_image = self.detector.generate_mask_from_diff(real_image, fake_image)
        mask_image = (mask_image).astype(np.uint8)
        
        # 获取关键点
        fake_landmarks = self.detector.get_landmarks(fake_image)
        real_landmarks = self.detector.get_landmarks(real_image)
        
        if not fake_landmarks or not real_landmarks:
            return {"error": "未检测到人脸", "description": ""}
        
        descriptions = []
        regions = ["face", "eyes", "nose", "mouth"]
        
        for region in regions:
            fake_region, is_forged = self.detector.extract_region(
                fake_image, fake_landmarks[0], mask_image, region)
            
            if is_forged:
                real_region, _ = self.detector.extract_region(
                    real_image, real_landmarks[0], mask_image, region)
                
                features, reasons = self.generator.analyze_region(
                    real_region, fake_region, region, fake_image)
                
                if features:
                    desc = self.generator.generate_description(features, reasons, region)
                    if self.generator.validate_description(desc):
                        descriptions.append(desc)
        
        description = " ".join(descriptions) if descriptions else ""
        
        return {
            "description": description,
            "has_description": len(descriptions) > 0
        }

    def process_single_method(self, method_name: str, fake_video_dir: str, 
                             num_frames: int = 3) -> Dict:
        """
        处理单个伪造方法的视频，按FFTG格式输出
        Args:
            method_name: 方法名称（如Face2Face, FaceSwap等）
            fake_video_dir: 该方法的伪造视频目录
            num_frames: 每个视频随机采样的帧数
        Returns:
            扁平化的字典 {fake_path: {fake_path, real_path, description, llm_result}}
        """
        # 获取所有伪造视频
        fake_videos = sorted(glob(os.path.join(fake_video_dir, "*.mp4")))
        
        print(f"\n{'='*60}")
        print(f"开始处理 [{method_name}] 数据集")
        print(f"伪造视频总数: {len(fake_videos)}")
        print(f"每个视频随机采样帧数: {num_frames}")
        print(f"{'='*60}\n")
        
        all_results = {}
        
        for fake_video_path in tqdm(fake_videos, desc=f"[{method_name}] 处理视频中"):
            fake_video_name = os.path.basename(fake_video_path)
            base_id = fake_video_name.split('_')[0]
            
            # 获取原始视频路径
            original_video_path = self.get_original_video_path(fake_video_name)
            if not original_video_path:
                continue
            
            # 为这对视频创建临时目录
            temp_dir = os.path.join(self.output_base_dir, "_temp_frames", method_name)
            fake_frame_dir = os.path.join(temp_dir, fake_video_name.replace('.mp4', ''))
            real_frame_dir = os.path.join(temp_dir, base_id)
            os.makedirs(fake_frame_dir, exist_ok=True)
            os.makedirs(real_frame_dir, exist_ok=True)
            
            # **随机**提取帧
            fake_frames = self.extract_frames_randomly(fake_video_path, fake_frame_dir, num_frames)
            real_frames = self.extract_frames_randomly(original_video_path, real_frame_dir, num_frames)
            
            if len(fake_frames) != len(real_frames):
                continue
            
            # 对每一对帧进行处理（使用相同的帧号）
            for (fake_frame_idx, fake_frame_path), (real_frame_idx, real_frame_path) in zip(fake_frames, real_frames):
                result = self.process_image_pair(fake_frame_path, real_frame_path)
                
                if "error" not in result and result["description"]:
                    # 构建FFTG格式的Key和Value
                    key = f"/{fake_video_name.replace('.mp4', '')}/{fake_frame_idx}.jpg"
                    
                    all_results[key] = {
                        "fake_path": f"/{method_name}_manipulated_sequences/{fake_video_name.replace('.mp4', '')}/{fake_frame_idx}.jpg",
                        "real_path": f"/FF_original_sequences/{base_id}/{fake_frame_idx}.jpg",
                        "description": result["description"],
                        "llm_result": ""  # 空字符串，等待第二阶段填充
                    }
            
            # 实时保存进度
            output_file = os.path.join(self.output_base_dir, f"FFTG_{method_name}.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(all_results, f, ensure_ascii=False, indent=2)
        
        print(f"\n[{method_name}] 处理完成! 成功生成标注: {len(all_results)} 条")
        
        return all_results

    def process_all_methods(self, methods_config: Dict[str, str], num_frames: int = 3):
        """
        批量处理多种伪造方法
        Args:
            methods_config: 方法配置字典 {方法名: 伪造视频目录}
            num_frames: 每个视频随机采样的帧数
        """
        print(f"\n{'#'*70}")
        print(f"# 多方法RAG批处理启动")
        print(f"# 待处理方法数: {len(methods_config)}")
        print(f"# 每视频采样帧数: {num_frames}")
        print(f"# 输出目录: {self.output_base_dir}")
        print(f"{'#'*70}\n")
        
        results_summary = {}
        
        for method_name, fake_video_dir in methods_config.items():
            result = self.process_single_method(method_name, fake_video_dir, num_frames)
            results_summary[method_name] = {
                "total_annotations": len(result),
                "output_file": f"FFTG_{method_name}.json"
            }
        
        # 清理临时文件
        import shutil
        temp_dir = os.path.join(self.output_base_dir, "_temp_frames")
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        
        # 打印最终汇总
        print(f"\n{'#'*70}")
        print(f"# 所有处理完成! 汇总:")
        print(f"{'#'*70}")
        for method_name, summary in results_summary.items():
            print(f"  ✓ {method_name}: {summary['total_annotations']} 条标注 → {summary['output_file']}")
        print(f"\n所有文件保存在: {self.output_base_dir}")
        print(f"{'#'*70}\n")


def main():
    """主函数 - 配置并运行多方法RAG处理"""
    
    # 原始视频目录（所有方法共用）
    ORIGINAL_VIDEO_DIR = r"d:\Tools\Trae_workspace\VLFFD-main\archive\FF_original sequences"
    
    # 输出目录
    OUTPUT_DIR = r"D:\Tools\Trae_workspace\VLFFD-main\data_me\RAG_original"
    
    # 创建RAG处理器
    rag = MultiMethodRAGProcessor(
        original_video_dir=ORIGINAL_VIDEO_DIR,
        output_base_dir=OUTPUT_DIR
    )
    
    # 配置要处理的伪造方法及其视频目录
    METHODS_CONFIG = {
        "Face2Face": r"d:\Tools\Trae_workspace\VLFFD-main\archive\Face2Face_manipulated_sequences",
        "FaceSwap": r"d:\Tools\Trae_workspace\VLFFD-main\archive\FaceSwap_manipulated_sequences",
        "NeuralTextures": r"d:\Tools\Trae_workspace\VLFFD-main\archive\NeuralTextures_manipulated_sequences",
    }
    
    # 运行批处理
    rag.process_all_methods(METHODS_CONFIG, num_frames=3)


if __name__ == "__main__":
    main()
