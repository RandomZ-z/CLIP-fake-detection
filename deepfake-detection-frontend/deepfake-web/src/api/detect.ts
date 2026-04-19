/**
 * 检测相关API接口
 * 封装伪脸检测相关的后端API调用
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { get, post, upload } from '@utils/request'
import type { 
  DetectRequest, 
  DetectResponse, 
  HistoryQueryParams 
} from '@types/detect'

/**
 * 检测API基础路径
 */
const BASE_URL = '/v1/detect'

/**
 * 上传图片进行伪脸检测
 * 
 * @param file 图片文件
 * @param onProgress 上传进度回调
 * @returns 检测任务响应
 */
export function uploadAndDetect(
  file: File, 
  onProgress?: (progress: number) => void
): Promise<DetectResponse> {
  return upload(`${BASE_URL}/upload`, file, onProgress)
}

/**
 * 使用Base64编码图片进行检测
 * 
 * @param request 检测请求参数
 * @returns 检测任务响应
 */
export function detectByBase64(request: DetectRequest): Promise<DetectResponse> {
  return post(`${BASE_URL}/detect`, request)
}

/**
 * 查询检测结果
 * 
 * @param taskId 检测任务ID
 * @returns 检测结果
 */
export function getDetectResult(taskId: string): Promise<DetectResponse> {
  return get(`${BASE_URL}/result/${taskId}`)
}

/**
 * 获取检测历史记录
 * 
 * @param params 查询参数
 * @returns 历史记录列表
 */
export function getDetectHistory(
  params?: HistoryQueryParams
): Promise<DetectResponse[]> {
  return get(`${BASE_URL}/history`, params)
}

/**
 * 取消检测任务
 * 
 * @param taskId 任务ID
 * @returns 操作结果
 */
export function cancelDetectTask(taskId: string): Promise<string> {
  return post(`${BASE_URL}/cancel/${taskId}`)
}

/**
 * 轮询查询检测结果
 * 用于持续查询任务状态直到完成
 * 
 * @param taskId 任务ID
 * @param interval 轮询间隔（毫秒），默认2000ms
 * @param timeout 超时时间（毫秒），默认60000ms
 * @returns Promise，resolve时返回最终结果
 */
export function pollDetectResult(
  taskId: string,
  interval: number = 2000,
  timeout: number = 60000
): Promise<DetectResponse> {
  return new Promise((resolve, reject) => {
    const startTime = Date.now()
    
    const poll = async () => {
      try {
        // 检查是否超时
        if (Date.now() - startTime > timeout) {
          reject(new Error('检测任务超时'))
          return
        }
        
        // 查询结果
        const result = await getDetectResult(taskId)
        
        // 检查任务状态
        if (result.status === 'COMPLETED' || result.status === 'FAILED') {
          resolve(result)
        } else {
          // 继续轮询
          setTimeout(poll, interval)
        }
      } catch (error) {
        reject(error)
      }
    }
    
    // 开始轮询
    poll()
  })
}
