/**
 * HTTP请求工具
 * 基于axios封装，统一处理请求拦截、响应拦截和错误处理
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import axios, { type AxiosInstance, type AxiosRequestConfig, type AxiosResponse } from 'axios'
import { ElMessage } from 'element-plus'
import type { ApiResponse } from '@types/detect'

/**
 * 创建axios实例
 */
const request: AxiosInstance = axios.create({
  // 基础URL，开发环境下通过vite代理转发
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  // 请求超时时间（毫秒）
  timeout: 30000,
  // 请求头配置
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * 请求拦截器
 * 在请求发送前统一处理，如添加token、设置loading等
 */
request.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    // 可以在这里添加认证token
    const token = localStorage.getItem('token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    return config
  },
  (error) => {
    // 请求错误处理
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

/**
 * 响应拦截器
 * 统一处理响应数据和错误
 */
request.interceptors.response.use(
  (response: AxiosResponse<ApiResponse<any>>) => {
    const res = response.data
    
    // 根据后端返回的状态码判断请求是否成功
    if (res.code === 200) {
      return res.data
    } else {
      // 业务错误，显示错误消息
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message || '请求失败'))
    }
  },
  (error) => {
    // HTTP错误处理
    let message = '网络错误'
    
    if (error.response) {
      // 服务器返回了错误状态码
      switch (error.response.status) {
        case 400:
          message = '请求参数错误'
          break
        case 401:
          message = '未授权，请重新登录'
          // 可以在这里处理登录过期逻辑
          break
        case 403:
          message = '拒绝访问'
          break
        case 404:
          message = '请求的资源不存在'
          break
        case 500:
          message = '服务器内部错误'
          break
        default:
          message = `请求失败: ${error.response.status}`
      }
    } else if (error.request) {
      // 请求发送成功但没有收到响应
      message = '服务器无响应'
    } else {
      // 请求配置出错
      message = error.message
    }
    
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

/**
 * 封装GET请求
 * 
 * @param url 请求地址
 * @param params 查询参数
 * @param config 额外配置
 * @returns Promise
 */
export function get<T>(url: string, params?: object, config?: AxiosRequestConfig): Promise<T> {
  return request.get(url, { params, ...config })
}

/**
 * 封装POST请求
 * 
 * @param url 请求地址
 * @param data 请求体数据
 * @param config 额外配置
 * @returns Promise
 */
export function post<T>(url: string, data?: object, config?: AxiosRequestConfig): Promise<T> {
  return request.post(url, data, config)
}

/**
 * 封装文件上传请求
 * 
 * @param url 请求地址
 * @param file 文件对象
 * @param onProgress 进度回调
 * @returns Promise
 */
export function upload<T>(
  url: string, 
  file: File, 
  onProgress?: (progress: number) => void
): Promise<T> {
  const formData = new FormData()
  formData.append('file', file)
  
  return request.post(url, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress && progressEvent.total) {
        const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
        onProgress(progress)
      }
    }
  })
}

export default request
