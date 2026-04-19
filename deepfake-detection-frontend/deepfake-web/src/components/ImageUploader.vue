<template>
  <!-- 图片上传组件 -->
  <div class="image-uploader">
    <!-- 上传区域 -->
    <el-upload
      class="upload-area"
      drag
      action="#"
      :auto-upload="false"
      :show-file-list="false"
      :on-change="handleFileChange"
      accept="image/*"
    >
      <!-- 有预览图时显示预览 -->
      <template v-if="previewUrl">
        <div class="preview-container">
          <img :src="previewUrl" alt="预览图" class="preview-image" />
          <div class="preview-overlay">
            <el-button type="primary" :icon="RefreshRight" @click.stop="handleReupload">
              重新上传
            </el-button>
          </div>
        </div>
      </template>
      
      <!-- 无预览图时显示上传提示 -->
      <template v-else>
        <el-icon class="upload-icon"><UploadFilled /></el-icon>
        <div class="upload-text">
          <span class="primary-text">点击或拖拽图片到此处上传</span>
          <span class="secondary-text">支持 JPG、PNG、BMP、WebP 格式，文件大小不超过 10MB</span>
        </div>
      </template>
    </el-upload>
    
    <!-- 上传进度条 -->
    <div v-if="isUploading" class="upload-progress">
      <el-progress 
        :percentage="uploadProgress" 
        :status="uploadProgress === 100 ? 'success' : ''"
        :stroke-width="8"
      />
      <p class="progress-text">{{ progressText }}</p>
    </div>
    
    <!-- 操作按钮 -->
    <div v-if="previewUrl && !isUploading" class="upload-actions">
      <el-button 
        type="primary" 
        size="large" 
        :icon="Search"
        :loading="isDetecting"
        @click="handleDetect"
      >
        {{ isDetecting ? '检测中...' : '开始检测' }}
      </el-button>
      <el-button size="large" @click="handleClear">
        清除
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 图片上传组件
 * 提供拖拽上传、图片预览和上传进度展示功能
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled, RefreshRight, Search } from '@element-plus/icons-vue'
import { useDetectStore } from '@stores/detect'
import type { UploadFileInfo } from '@types/detect'

/**
 * 组件属性定义
 */
const props = defineProps<{
  modelValue: UploadFileInfo | null
}>()

/**
 * 组件事件定义
 */
const emit = defineEmits<{
  (e: 'update:modelValue', value: UploadFileInfo | null): void
  (e: 'upload-success', fileInfo: UploadFileInfo): void
  (e: 'upload-error', error: string): void
}>()

// 获取检测store
const detectStore = useDetectStore()

// 本地状态
const previewUrl = ref('')
const selectedFile = ref<File | null>(null)
const isUploading = ref(false)

// 从store获取状态
const uploadProgress = computed(() => detectStore.uploadProgress)
const isDetecting = computed(() => detectStore.isDetecting)

/**
 * 进度文本
 */
const progressText = computed(() => {
  if (uploadProgress.value < 100) {
    return `正在上传... ${uploadProgress.value}%`
  }
  return '上传完成，正在检测...'
})

/**
 * 处理文件选择
 * 
 * @param uploadFile 上传的文件对象
 */
function handleFileChange(uploadFile: any) {
  const file = uploadFile.raw as File
  
  // 验证文件类型
  if (!file.type.startsWith('image/')) {
    ElMessage.error('请上传有效的图片文件')
    emit('upload-error', '文件类型错误')
    return
  }
  
  // 验证文件大小（10MB）
  const maxSize = 10 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过10MB')
    emit('upload-error', '文件过大')
    return
  }
  
  // 保存文件
  selectedFile.value = file
  
  // 生成预览URL
  previewUrl.value = URL.createObjectURL(file)
  
  // 构建文件信息对象
  const fileInfo: UploadFileInfo = {
    file,
    name: file.name,
    size: file.size,
    type: file.type,
    previewUrl: previewUrl.value
  }
  
  // 更新v-model
  emit('update:modelValue', fileInfo)
  
  // 触发上传成功事件
  emit('upload-success', fileInfo)
  
  ElMessage.success('图片上传成功')
}

/**
 * 处理重新上传
 */
function handleReupload() {
  // 清除当前选择
  handleClear()
}

/**
 * 处理清除
 */
function handleClear() {
  // 释放预览URL
  if (previewUrl.value) {
    URL.revokeObjectURL(previewUrl.value)
  }
  
  // 重置状态
  previewUrl.value = ''
  selectedFile.value = null
  isUploading.value = false
  
  // 清除store中的状态
  detectStore.clearCurrentTask()
  
  // 更新v-model
  emit('update:modelValue', null)
}

/**
 * 处理检测
 */
function handleDetect() {
  if (!selectedFile.value) {
    ElMessage.warning('请先上传图片')
    return
  }
  
  // 触发检测事件，由父组件处理
  if (props.modelValue) {
    emit('upload-success', props.modelValue)
  }
}

/**
 * 格式化文件大小
 * 
 * @param bytes 字节数
 * @returns 格式化后的字符串
 */
function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}
</script>

<style scoped lang="scss">
.image-uploader {
  height: 100%;
  display: flex;
  flex-direction: column;
  
  .upload-area {
    flex: 1;
    
    :deep(.el-upload) {
      width: 100%;
      height: 100%;
    }
    
    :deep(.el-upload-dragger) {
      width: 100%;
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      border: 2px dashed $border-color;
      border-radius: $card-radius;
      background-color: $bg-color;
      transition: all 0.3s;
      
      &:hover {
        border-color: $primary-color;
        background-color: rgba($primary-color, 0.02);
      }
      
      &.is-dragover {
        border-color: $primary-color;
        background-color: rgba($primary-color, 0.05);
      }
    }
  }
  
  .upload-icon {
    font-size: 48px;
    color: $text-placeholder;
    margin-bottom: 16px;
  }
  
  .upload-text {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    
    .primary-text {
      font-size: 16px;
      color: $text-primary;
      font-weight: 500;
    }
    
    .secondary-text {
      font-size: 13px;
      color: $text-secondary;
    }
  }
  
  .preview-container {
    position: relative;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    
    .preview-image {
      max-width: 100%;
      max-height: 380px;
      object-fit: contain;
      border-radius: 4px;
    }
    
    .preview-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background-color: rgba(0, 0, 0, 0.5);
      display: flex;
      align-items: center;
      justify-content: center;
      opacity: 0;
      transition: opacity 0.3s;
      border-radius: $card-radius;
    }
    
    &:hover .preview-overlay {
      opacity: 1;
    }
  }
  
  .upload-progress {
    margin-top: 20px;
    padding: 16px;
    background-color: $bg-color;
    border-radius: $button-radius;
    
    .progress-text {
      text-align: center;
      margin-top: 10px;
      font-size: 13px;
      color: $text-secondary;
    }
  }
  
  .upload-actions {
    margin-top: 20px;
    display: flex;
    justify-content: center;
    gap: 12px;
  }
}
</style>
