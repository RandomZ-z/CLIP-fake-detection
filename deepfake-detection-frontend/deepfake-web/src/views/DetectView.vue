<template>
  <!-- 伪脸检测页面 -->
  <div class="detect-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>
        <el-icon><Search /></el-icon>
        伪脸检测
      </h2>
      <p>上传图片，使用基于CLIP的深度学习模型检测是否为伪造人脸</p>
    </div>
    
    <!-- 主内容区 -->
    <div class="detect-content">
      <!-- 左侧：图片上传区 -->
      <el-card class="upload-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>图片上传</span>
          </div>
        </template>
        
        <!-- 上传组件 -->
        <ImageUploader
          v-model="uploadedFile"
          @upload-success="handleUploadSuccess"
          @upload-error="handleUploadError"
        />
      </el-card>
      
      <!-- 右侧：检测结果区 -->
      <el-card class="result-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>检测结果</span>
            <el-tag v-if="currentStatus" :type="statusTagType" effect="dark">
              {{ statusText }}
            </el-tag>
          </div>
        </template>
        
        <!-- 结果展示组件 -->
        <DetectResult
          :task="currentTask"
          :is-detecting="isDetecting"
          :progress="detectProgress"
        />
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 伪脸检测页面
 * 提供图片上传和检测结果展示功能
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useDetectStore } from '@stores/detect'
import ImageUploader from '@components/ImageUploader.vue'
import DetectResult from '@components/DetectResult.vue'
import { uploadAndDetect, pollDetectResult } from '@api/detect'
import type { UploadFileInfo, DetectResponse } from '@types/detect'

// 获取检测store
const detectStore = useDetectStore()

// 从store获取状态
const uploadedFile = computed({
  get: () => detectStore.uploadedFile,
  set: (val) => detectStore.setUploadedFile(val)
})
const currentTask = computed(() => detectStore.currentTask)
const isDetecting = computed(() => detectStore.isDetecting)
const detectProgress = computed(() => detectStore.detectProgress)
const currentStatus = computed(() => detectStore.currentStatus)

/**
 * 状态标签类型
 */
const statusTagType = computed(() => {
  switch (currentStatus.value) {
    case 'COMPLETED':
      return detectStore.isFake ? 'danger' : 'success'
    case 'PROCESSING':
      return 'primary'
    case 'FAILED':
      return 'danger'
    default:
      return 'info'
  }
})

/**
 * 状态文本
 */
const statusText = computed(() => {
  switch (currentStatus.value) {
    case 'PENDING':
      return '待处理'
    case 'PROCESSING':
      return '检测中'
    case 'COMPLETED':
      return detectStore.isFake ? '检测到伪脸' : '真实人脸'
    case 'FAILED':
      return '检测失败'
    default:
      return ''
  }
})

/**
 * 处理上传成功
 * 
 * @param fileInfo 上传的文件信息
 */
async function handleUploadSuccess(fileInfo: UploadFileInfo) {
  try {
    // 开始检测
    detectStore.startDetecting()
    detectStore.setUploadProgress(100)
    
    // 上传图片并创建检测任务
    const response = await uploadAndDetect(fileInfo.file, (progress) => {
      detectStore.setUploadProgress(progress)
    })
    
    // 保存任务信息
    detectStore.setCurrentTask(response)
    
    // 轮询检测结果
    pollResult(response.taskId)
    
  } catch (error) {
    console.error('检测失败:', error)
    ElMessage.error('检测任务创建失败，请重试')
    detectStore.stopDetecting()
  }
}

/**
 * 处理上传错误
 * 
 * @param error 错误信息
 */
function handleUploadError(error: string) {
  ElMessage.error(error)
}

/**
 * 轮询检测结果
 * 
 * @param taskId 任务ID
 */
async function pollResult(taskId: string) {
  try {
    // 模拟进度更新
    const progressInterval = setInterval(() => {
      if (detectStore.detectProgress < 90) {
        detectStore.setDetectProgress(detectStore.detectProgress + 10)
      }
    }, 500)
    
    // 轮询获取结果
    const result = await pollDetectResult(taskId, 1500, 60000)
    
    // 清除进度定时器
    clearInterval(progressInterval)
    detectStore.setDetectProgress(100)
    
    // 更新结果
    detectStore.setCurrentTask(result)
    detectStore.addToHistory(result)
    detectStore.stopDetecting()
    
    // 显示结果提示
    if (result.isFake) {
      ElMessage.warning(`检测到疑似伪造人脸，置信度: ${(result.confidence! * 100).toFixed(1)}%`)
    } else {
      ElMessage.success(`检测到真实人脸，置信度: ${(result.confidence! * 100).toFixed(1)}%`)
    }
    
  } catch (error) {
    console.error('获取检测结果失败:', error)
    ElMessage.error('获取检测结果失败，请刷新页面重试')
    detectStore.stopDetecting()
  }
}

// 组件卸载时清理
watch(() => detectStore.currentTaskId, (newVal, oldVal) => {
  if (oldVal && !newVal) {
    // 任务被清除时的处理
  }
})
</script>

<style scoped lang="scss">
.detect-page {
  min-height: 100vh;
  padding: 100px 5% 60px;
  
  .page-header {
    margin-bottom: 36px;
    
    h2 {
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: clamp(28px, 3vw, 38px);
      font-weight: 800;
      color: #1a1a1a;
      margin-bottom: 12px;
      letter-spacing: -0.5px;
      
      .el-icon {
        color: #667eea;
        background: rgba(102, 126, 234, 0.08);
        padding: 10px;
        border-radius: 12px;
        font-size: 24px;
      }
    }
    
    p {
      color: #666;
      font-size: 16px;
      line-height: 1.6;
    }
  }
  
  .detect-content {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 28px;
    max-width: 1600px;
    
    @media (max-width: 1100px) {
      grid-template-columns: 1fr;
    }
  }
  
  .upload-card,
  .result-card {
    min-height: 520px;
    border-radius: 20px;
    border: none;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.06);
    transition: transform 0.35s ease, box-shadow 0.35s ease;
    
    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 15px 45px rgba(0, 0, 0, 0.1);
    }
    
    :deep(.el-card__header) {
      padding: 20px 26px;
      border-bottom: 1px solid rgba(0, 0, 0, 0.05);
      background: linear-gradient(to right, transparent, rgba(102, 126, 234, 0.02));
    }
    
    :deep(.el-card__body) {
      padding: 26px;
      height: calc(100% - 65px);
    }
  }
  
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    
    span {
      font-size: 17px;
      font-weight: 600;
      color: #1a1a1a;
    }
  }
}
</style>
