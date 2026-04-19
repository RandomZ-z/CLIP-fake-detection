# Deepfake Detection Frontend

基于CLIP的伪脸检测系统前端项目 - Spring Boot + Vue3 前后端分离架构

## 项目结构

```
deepfake-detection-frontend/
├── deepfake-api/                    # Spring Boot API网关模块
│   ├── src/main/java/com/deepfake/api/
│   │   ├── controller/              # REST API控制器
│   │   ├── service/                 # 业务服务层
│   │   ├── dto/                     # 数据传输对象
│   │   ├── config/                  # 配置类
│   │   └── ApiGatewayApplication.java
│   ├── src/main/resources/
│   │   └── application.yml          # 配置文件
│   └── pom.xml                      # Maven配置
│
└── deepfake-web/                    # Vue3前端项目
    ├── src/
    │   ├── api/                     # API接口定义
    │   ├── assets/                  # 静态资源
    │   ├── components/              # 公共组件
    │   │   ├── ImageUploader.vue    # 图片上传组件
    │   │   └── DetectResult.vue     # 检测结果组件
    │   ├── views/                   # 页面视图
    │   │   ├── Layout.vue           # 布局组件
    │   │   ├── DetectView.vue       # 检测页面
    │   │   ├── HistoryView.vue      # 历史记录页面
    │   │   ├── AboutView.vue        # 关于页面
    │   │   └── NotFoundView.vue     # 404页面
    │   ├── router/                  # 路由配置
    │   ├── stores/                  # Pinia状态管理
    │   ├── utils/                   # 工具函数
    │   ├── types/                   # TypeScript类型定义
    │   └── styles/                  # 样式文件
    ├── package.json
    ├── vite.config.ts
    └── tsconfig.json
```

## 技术栈

### 后端 (deepfake-api)
- **框架**: Spring Boot 3.x
- **Java版本**: Java 17
- **主要依赖**:
  - Spring Web
  - Spring WebSocket
  - Spring Validation
  - Lombok

### 前端 (deepfake-web)
- **框架**: Vue 3 + TypeScript
- **构建工具**: Vite
- **UI组件库**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP客户端**: Axios
- **样式**: SCSS

## 快速开始

### 1. 启动后端服务

```bash
cd deepfake-api

# 使用Maven运行
mvn spring-boot:run

# 或者打包后运行
mvn clean package
java -jar target/deepfake-api-1.0.0.jar
```

后端服务默认运行在 `http://localhost:8080`

### 2. 启动前端服务

```bash
cd deepfake-web

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务默认运行在 `http://localhost:5173`

### 3. 访问应用

打开浏览器访问: http://localhost:5173

## API接口文档

### 检测相关接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/v1/detect/upload` | POST | 上传图片进行检测 |
| `/api/v1/detect/detect` | POST | 使用Base64图片进行检测 |
| `/api/v1/detect/result/{taskId}` | GET | 查询检测结果 |
| `/api/v1/detect/history` | GET | 获取检测历史 |
| `/api/v1/detect/cancel/{taskId}` | POST | 取消检测任务 |

### 请求示例

**上传图片检测:**
```bash
curl -X POST http://localhost:8080/api/v1/detect/upload \
  -F "file=@/path/to/image.jpg"
```

**查询结果:**
```bash
curl http://localhost:8080/api/v1/detect/result/{taskId}
```

## 核心功能

### 1. 图片上传与检测
- 支持拖拽上传和点击上传
- 支持 JPG、PNG、BMP、WebP 格式
- 文件大小限制 10MB
- 实时显示上传进度

### 2. 检测结果展示
- 检测结果状态显示（真实/伪脸）
- 置信度可视化进度条
- 注意力热力图展示（如可用）
- 任务信息和处理耗时

### 3. 检测历史
- 历史记录列表展示
- 支持分页查询
- 查看检测详情
- 删除历史记录

### 4. 实时进度
- 上传进度实时显示
- 检测进度实时更新
- 检测状态实时反馈

## 开发说明

### 后端开发

当前后端使用模拟数据进行检测演示。实际项目中需要:

1. 集成真实的CLIP模型检测服务
2. 添加数据库持久化（推荐MySQL/PostgreSQL）
3. 添加Redis缓存
4. 实现WebSocket实时进度推送
5. 添加用户认证和权限控制

### 前端开发

```bash
# 代码规范检查
npm run lint

# TypeScript类型检查
npm run type-check

# 构建生产环境
npm run build
```

## 配置说明

### 后端配置 (application.yml)

```yaml
server:
  port: 8080  # 服务端口

spring:
  servlet:
    multipart:
      max-file-size: 10MB      # 单个文件最大大小
      max-request-size: 50MB   # 请求最大大小
```

### 前端配置 (vite.config.ts)

```typescript
server: {
  port: 5173,
  proxy: {
    '/api': {
      target: 'http://localhost:8080',  // 后端API地址
      changeOrigin: true
    }
  }
}
```

## 浏览器支持

- Chrome >= 88
- Firefox >= 78
- Safari >= 14
- Edge >= 88

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。
