/**
 * 检测状态管理Store
 * 使用Pinia管理检测任务的全局状态
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { DetectResponse, TaskStatus, UploadFileInfo } from '@types/detect'

/**
 * 检测Store定义
 */
export const useDetectStore = defineStore('detect', () => {
  // ==================== State ====================
  
  /**
   * 当前检测任务
   */
  const currentTask = ref<DetectResponse | null>(null)
  
  /**
   * 上传的文件信息
   */
  const uploadedFile = ref<UploadFileInfo | null>(null)
  
  /**
   * 检测历史记录
   */
  const history = ref<DetectResponse[]>([])
  
  /**
   * 是否正在检测中
   */
  const isDetecting = ref(false)
  
  /**
   * 上传进度 (0-100)
   */
  const uploadProgress = ref(0)
  
  /**
   * 检测进度 (0-100)
   */
  const detectProgress = ref(0)

  // ==================== Getters ====================
  
  /**
   * 当前任务ID
   */
  const currentTaskId = computed(() => currentTask.value?.taskId || '')
  
  /**
   * 当前任务状态
   */
  const currentStatus = computed(() => currentTask.value?.status || null)
  
  /**
   * 是否已完成检测
   */
  const isCompleted = computed(() => currentStatus.value === 'COMPLETED')
  
  /**
   * 是否检测失败
   */
  const isFailed = computed(() => currentStatus.value === 'FAILED')
  
  /**
   * 检测结果是否为伪脸
   */
  const isFake = computed(() => currentTask.value?.isFake || false)
  
  /**
   * 检测置信度
   */
  const confidence = computed(() => currentTask.value?.confidence || 0)
  
  /**
   * 是否有热力图
   */
  const hasHeatmap = computed(() => !!currentTask.value?.heatmapBase64)

  // ==================== Actions ====================
  
  /**
   * 设置当前检测任务
   * 
   * @param task 检测任务
   */
  function setCurrentTask(task: DetectResponse | null) {
    currentTask.value = task
  }
  
  /**
   * 更新任务状态
   * 
   * @param status 新状态
   */
  function updateTaskStatus(status: TaskStatus) {
    if (currentTask.value) {
      currentTask.value.status = status
    }
  }
  
  /**
   * 设置上传的文件
   * 
   * @param file 文件信息
   */
  function setUploadedFile(file: UploadFileInfo | null) {
    uploadedFile.value = file
  }
  
  /**
   * 设置上传进度
   * 
   * @param progress 进度值
   */
  function setUploadProgress(progress: number) {
    uploadProgress.value = Math.min(100, Math.max(0, progress))
  }
  
  /**
   * 设置检测进度
   * 
   * @param progress 进度值
   */
  function setDetectProgress(progress: number) {
    detectProgress.value = Math.min(100, Math.max(0, progress))
  }
  
  /**
   * 开始检测
   */
  function startDetecting() {
    isDetecting.value = true
    detectProgress.value = 0
  }
  
  /**
   * 结束检测
   */
  function stopDetecting() {
    isDetecting.value = false
  }
  
  /**
   * 添加历史记录
   * 
   * @param task 检测任务
   */
  function addToHistory(task: DetectResponse) {
    // 避免重复添加
    const exists = history.value.find(item => item.taskId === task.taskId)
    if (!exists) {
      history.value.unshift(task)
    }
  }
  
  /**
   * 设置历史记录
   * 
   * @param tasks 任务列表
   */
  function setHistory(tasks: DetectResponse[]) {
    history.value = tasks
  }
  
  /**
   * 清除当前任务
   */
  function clearCurrentTask() {
    currentTask.value = null
    uploadedFile.value = null
    uploadProgress.value = 0
    detectProgress.value = 0
    isDetecting.value = false
  }
  
  /**
   * 重置Store
   */
  function reset() {
    clearCurrentTask()
    history.value = []
  }

  // ==================== Return ====================
  
  return {
    // State
    currentTask,
    uploadedFile,
    history,
    isDetecting,
    uploadProgress,
    detectProgress,
    // Getters
    currentTaskId,
    currentStatus,
    isCompleted,
    isFailed,
    isFake,
    confidence,
    hasHeatmap,
    // Actions
    setCurrentTask,
    updateTaskStatus,
    setUploadedFile,
    setUploadProgress,
    setDetectProgress,
    startDetecting,
    stopDetecting,
    addToHistory,
    setHistory,
    clearCurrentTask,
    reset
  }
})
