# VLFFD - Visual-Linguistic Face Forgery Detection

基于 CLIP 的深度伪造人脸检测系统 - 包含前端界面与核心算法实现

## 项目概述

本项目是一个完整的深度伪造人脸检测系统，包含：

- **VLFFD-main**: 核心算法模块，包含 FFTG 文本生成器和 CLIP 模型微调
- **deepfake-detection-frontend**: 前后端分离的 Web 应用界面

![avatar](./VLFFD-main/image.png)

***

## 项目结构

```
Trae_workspace/
├── VLFFD-main/                          # 核心算法模块
│   ├── CLIP/                            # CLIP 模型相关
│   │   ├── model/                       # 预训练模型
│   │   │   └── clip-p14-336/            # CLIP ViT-L/14 模型
│   │   └── finetuned_v5/                # 微调后的模型
│   │       ├── best/                    # 最佳模型
│   │       └── checkpoint_epoch_*.pt    # 训练检查点
│   ├── data_me/                         # 数据集
│   │   └── RAG_original/                # FFTG 标注数据
│   ├── clip_finetune.py                 # CLIP 微调脚本
│   ├── clip_finetune_v2.py              # CLIP 微调脚本 v2
│   ├── clip_inference.py                # 推理脚本
│   ├── custom_rag.py                    # 自定义 RAG 标注生成
│   ├── batch_rag.py                     # 批量 RAG 处理
│   ├── raw_annotation.py                # 原始标注生成
│   ├── fftg_gpt.py                      # FFTG GPT 文本生成
│   ├── fftg_qwen.py                     # FFTG Qwen 文本生成
│   └── shape_predictor_68_face_landmarks.dat  # 人脸关键点模型
│
└── deepfake-detection-frontend/         # 前端项目
    ├── deepfake-api/                    # Spring Boot API 网关
    │   ├── src/main/java/com/deepfake/api/
    │   │   ├── controller/              # REST API 控制器
    │   │   ├── service/                 # 业务服务层
    │   │   ├── dto/                     # 数据传输对象
    │   │   └── config/                  # 配置类
    │   └── pom.xml
    │
    └── deepfake-web/                    # Vue3 前端
        ├── src/
        │   ├── api/                     # API 接口定义
        │   ├── components/              # 公共组件
        │   ├── views/                   # 页面视图
        │   ├── router/                  # 路由配置
        │   └── stores/                  # Pinia 状态管理
        └── package.json
```

***

## 核心算法模块 (VLFFD-main)

### FFTG Pipeline (Face Forgery Text Generator)

FFTG 是一个创新的标注管道，包含两个主要部分：

#### 1. Raw Annotation Generation (RAG)

- 通过比较真实和伪造图像生成伪造掩码
- 评估每个面部组件（眼睛、鼻子、嘴巴、整脸）的伪造程度
- 使用手工特征估计伪造类型
- 将这些元素组合成原始标注

#### 2. Annotation Refinement

- 使用多模态大语言模型（如 GPT-4o、Qwen）进一步精炼标注
- 采用四种提示策略：视觉提示、引导提示、任务描述提示和预定义提示

### CLIP 模型微调

使用 FFTG 生成的标注数据对 CLIP ViT-L/14 进行对比学习微调：

**微调策略：**

- 对比学习：将伪造图像与其描述拉近，与真实图像描述推远
- 图像-文本对齐：使用 llm\_result 中的精细化描述作为文本监督信号
- 冻结视觉编码器前 N 层，仅微调后几层 + 文本投影层

**训练配置：**

```python
BATCH_SIZE = 4
LEARNING_RATE = 5e-6
NUM_EPOCHS = 30
TEMPERATURE = 0.07
FREEZE_VISION_LAYERS = 20  # ViT-L/14 共24层
```

### 数据格式

JSON 数据存储格式：

```json
{
  "/path/to/image.jpg": {
    "fake_path": "/path/to/fake/image.jpg",
    "real_path": "/path/to/real/image.jpg",
    "description": "This image appears to be manipulated...",
    "llm_result": {
      "real_image_captions": [...],
      "fake_image_captions": [...]
    }
  }
}
```

***

## 前端项目 (deepfake-detection-frontend)

### 技术栈

#### 后端 (deepfake-api)

- **框架**: Spring Boot 3.x
- **Java版本**: Java 17
- **主要依赖**: Spring Web, Spring WebSocket, Spring Validation, Lombok

#### 前端 (deepfake-web)

- **框架**: Vue 3 + TypeScript
- **构建工具**: Vite
- **UI组件库**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP客户端**: Axios
- **样式**: SCSS

### 核心功能

1. **图片上传与检测**
   - 支持拖拽上传和点击上传
   - 支持 JPG、PNG、BMP、WebP 格式
   - 文件大小限制 10MB
   - 实时显示上传进度
2. **检测结果展示**
   - 检测结果状态显示（真实/伪脸）
   - 置信度可视化进度条
   - 注意力热力图展示
   - 任务信息和处理耗时
3. **检测历史**
   - 历史记录列表展示
   - 支持分页查询
   - 查看检测详情

***

## 快速开始

### 1. 环境准备

#### Python 环境 (算法模块)

```bash
pip install opencv-python numpy dlib scikit-image tqdm torch transformers pillow
```

#### Node.js 环境 (前端)

```bash
# 需要 Node.js 16+
node -v
```

### 2. 核心算法使用

#### 生成原始标注

```bash
cd VLFFD-main
python raw_annotation.py
```

#### 使用 FFTG 生成精炼标注

```bash
python fftg_gpt.py   # 使用 GPT-4o
python fftg_qwen.py  # 使用 Qwen
```

#### CLIP 模型微调

```bash
python clip_finetune.py
```

#### 推理检测

```bash
python clip_inference.py --image <图片路径>
python clip_inference.py --image test.jpg --model CLIP/finetuned_v5/best
```

### 3. 启动前端服务

#### 启动后端 API

**方式一：Python Flask API（推荐）**

使用 Flask API 直接调用微调后的 CLIP 模型进行检测：

```bash
cd deepfake-detection-frontend/deepfake-api
python clip_api_server.py --port 5000
```

Flask API 服务运行在 `http://localhost:5000`

**方式二：Spring Boot API（演示模式）**

使用 Spring Boot 作为 API 网关（需要安装 Maven）：

```bash
cd deepfake-detection-frontend/deepfake-api
mvn spring-boot:run
```

Spring Boot 服务运行在 `http://localhost:8080`

> **注意**：推荐使用 Flask API，它直接调用微调后的 CLIP 模型进行真实检测。Spring Boot API 目前使用模拟数据。

#### 启动前端

```bash
cd deepfake-detection-frontend/deepfake-web
npm install
npm run dev
```

前端服务默认运行在 `http://localhost:5173`

### 4. 访问应用

打开浏览器访问: <http://localhost:5173>

***

## API 接口文档

### 检测相关接口

| 接口                               | 方法   | 描述               |
| -------------------------------- | ---- | ---------------- |
| `/api/v1/detect/upload`          | POST | 上传图片进行检测         |
| `/api/v1/detect/detect`          | POST | 使用 Base64 图片进行检测 |
| `/api/v1/detect/result/{taskId}` | GET  | 查询检测结果           |
| `/api/v1/detect/history`         | GET  | 获取检测历史           |
| `/api/v1/detect/cancel/{taskId}` | POST | 取消检测任务           |

### 请求示例

**上传图片检测：**

```bash
curl -X POST http://localhost:8080/api/v1/detect/upload \
  -F "file=@/path/to/image.jpg"
```

**查询结果：**

```bash
curl http://localhost:8080/api/v1/detect/result/{taskId}
```

***

## 配置说明

### 后端配置 (application.yml)

```yaml
server:
  port: 8080

spring:
  servlet:
    multipart:
      max-file-size: 10MB
      max-request-size: 50MB
```

### 前端配置 (vite.config.ts)

**连接 Flask API（推荐）：**

```typescript
server: {
  port: 5173,
  proxy: {
    '/api': {
      target: 'http://localhost:5000',  // Flask API
      changeOrigin: true
    }
  }
}
```

**连接 Spring Boot API：**

```typescript
server: {
  port: 5173,
  proxy: {
    '/api': {
      target: 'http://localhost:8080',  // Spring Boot API
      changeOrigin: true
    }
  }
}
```

### Flask API 配置 (clip_api_server.py)

```python
MODEL_PATH = "VLFFD-main/CLIP/finetuned_v5/best"  # 微调后的模型路径
CKPT_DIR = "VLFFD-main/CLIP/finetuned_v5"         # 检查点目录

# 启动命令
python clip_api_server.py --port 5000
```

### CLIP 微调配置 (clip\_finetune.py)

```python
MODEL_PATH = "CLIP/model/clip-p14-336/AI-ModelScope/clip-vit-large-patch14"
DATA_FILE = "data_me/RAG_original/FFTG_Deepfakes.json"
OUTPUT_DIR = "CLIP/finetuned"
BATCH_SIZE = 4
LEARNING_RATE = 5e-6
NUM_EPOCHS = 30
```

***

## 开发说明

### 算法开发

1. 数据准备：将视频数据放置在 `archive/` 目录
2. 标注生成：运行 `raw_annotation.py` 生成原始标注
3. 标注精炼：运行 `fftg_gpt.py` 或 `fftg_qwen.py` 生成精炼标注
4. 模型训练：运行 `clip_finetune.py` 进行模型微调
5. 模型推理：运行 `clip_inference.py` 进行检测

### 前端开发

```bash
# 代码规范检查
npm run lint

# TypeScript 类型检查
npm run type-check

# 构建生产环境
npm run build
```

***

## 浏览器支持

- Chrome >= 88
- Firefox >= 78
- Safari >= 14
- Edge >= 88

***

## 引用

如果您在研究中使用本项目，请引用：

```
@inproceedings{vlffd2025,
  title={Towards General Visual-Linguistic Face Forgery Detection},
  author={},
  booktitle={CVPR},
  year={2025}
}
```

***

## 许可证

MIT License

***

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。
