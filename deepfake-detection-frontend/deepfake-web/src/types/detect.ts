/**
 * 检测相关类型定义
 * 定义检测请求、响应和状态相关的TypeScript类型
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

/**
 * 检测请求接口
 */
export interface DetectRequest {
  /** 图片Base64编码数据 */
  imageBase64?: string
  /** 图片URL地址 */
  imageUrl?: string
  /** 文件名 */
  fileName?: string
  /** 检测模型类型 */
  modelType?: string
  /** 是否返回热力图 */
  returnHeatmap?: boolean
}

/**
 * 检测响应接口
 */
export interface DetectResponse {
  /** 检测任务ID */
  taskId: string
  /** 检测结果：true-伪脸，false-真实人脸 */
  isFake?: boolean
  /** 置信度分数 (0-1) */
  confidence?: number
  /** 检测结果描述 */
  resultMessage?: string
  /** 热力图Base64数据 */
  heatmapBase64?: string
  /** 原始图片Base64 */
  originalImageBase64?: string
  /** 检测状态 */
  status: TaskStatus
  /** 检测完成时间 */
  detectTime?: string
  /** 处理耗时（毫秒） */
  processingTime?: number
}

/**
 * 检测任务状态枚举
 */
export type TaskStatus = 'PENDING' | 'PROCESSING' | 'COMPLETED' | 'FAILED' | 'CANCELLED'

/**
 * 统一API响应接口
 */
export interface ApiResponse<T> {
  /** 响应状态码 */
  code: number
  /** 响应消息 */
  message: string
  /** 响应数据 */
  data: T
  /** 响应时间戳 */
  timestamp: string
}

/**
 * 检测历史记录查询参数
 */
export interface HistoryQueryParams {
  /** 页码 */
  page?: number
  /** 每页大小 */
  size?: number
}

/**
 * 检测进度消息接口（WebSocket）
 */
export interface DetectProgressMessage {
  /** 任务ID */
  taskId: string
  /** 进度百分比 (0-100) */
  progress: number
  /** 当前状态描述 */
  status: string
  /** 状态码 */
  statusCode: TaskStatus
  /** 消息内容 */
  message?: string
}

/**
 * 上传文件信息接口
 */
export interface UploadFileInfo {
  /** 文件对象 */
  file: File
  /** 文件名称 */
  name: string
  /** 文件大小 */
  size: number
  /** 文件类型 */
  type: string
  /** 预览URL */
  previewUrl: string
}
