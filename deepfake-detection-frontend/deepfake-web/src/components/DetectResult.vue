<template>
  <!-- 检测结果展示组件 -->
  <div class="detect-result">
    <!-- 空状态 -->
    <div v-if="!task" class="empty-state">
      <el-empty description="暂无检测结果">
        <template #image>
          <el-icon :size="80" color="#dcdfe6"><DataAnalysis /></el-icon>
        </template>
        <p class="empty-tip">上传图片并点击"开始检测"查看结果</p>
      </el-empty>
    </div>
    
    <!-- 检测中状态 -->
    <div v-else-if="isDetecting || task.status === 'PENDING' || task.status === 'PROCESSING'" class="detecting-state">
      <div class="detecting-animation">
        <div class="pulse-ring"></div>
        <div class="pulse-ring"></div>
        <div class="pulse-ring"></div>
        <el-icon :size="48" color="#409eff"><Loading /></el-icon>
      </div>
      <h3 class="detecting-title">正在检测中...</h3>
      <p class="detecting-desc">AI模型正在分析图片特征，请稍候</p>
      <el-progress 
        :percentage="progress" 
        :stroke-width="10"
        :show-text="true"
        class="detecting-progress"
      />
    </div>
    
    <!-- 检测结果 -->
    <div v-else-if="task.status === 'COMPLETED'" class="result-state">
      <!-- 结果概览 -->
      <div class="result-overview" :class="{ 'is-fake': task.isFake }">
        <div class="result-icon">
          <el-icon v-if="task.isFake" :size="48" color="#f56c6c"><WarningFilled /></el-icon>
          <el-icon v-else :size="48" color="#67c23a"><CircleCheckFilled /></el-icon>
        </div>
        <h3 class="result-title">
          {{ task.isFake ? '检测到疑似伪造人脸' : '检测到真实人脸' }}
        </h3>
        <p class="result-message">{{ task.resultMessage }}</p>
      </div>
      
      <!-- 置信度展示 -->
      <div class="confidence-section">
        <div class="confidence-header">
          <span class="label">置信度</span>
          <span class="value" :class="{ 'is-fake': task.isFake }">
            {{ (task.confidence! * 100).toFixed(1) }}%
          </span>
        </div>
        <div class="confidence-bar-wrapper">
          <el-progress
            :percentage="(task.confidence! * 100).toFixed(1)"
            :color="task.isFake ? '#f56c6c' : '#67c23a'"
            :stroke-width="12"
            :show-text="false"
            class="confidence-progress"
          />
        </div>
        <div class="confidence-labels">
          <span class="label-real">真实</span>
          <span class="label-fake">伪造</span>
        </div>
      </div>
      
      <!-- 热力图展示 -->
      <div v-if="task.heatmapBase64" class="heatmap-section">
        <h4 class="section-title">
          <el-icon><View /></el-icon>
          注意力热力图
        </h4>
        <p class="section-desc">模型关注的区域，颜色越红表示越可疑</p>
        <div class="heatmap-container">
          <img :src="`data:image/png;base64,${task.heatmapBase64}`" alt="热力图" />
        </div>
      </div>
      
      <!-- 任务信息 -->
      <div class="task-info">
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="任务ID">{{ task.taskId }}</el-descriptions-item>
          <el-descriptions-item label="检测时间">{{ formatTime(task.detectTime) }}</el-descriptions-item>
          <el-descriptions-item label="处理耗时">{{ task.processingTime }}ms</el-descriptions-item>
        </el-descriptions>
      </div>
    </div>
    
    <!-- 检测失败 -->
    <div v-else-if="task.status === 'FAILED'" class="error-state">
      <el-icon :size="64" color="#f56c6c"><CircleCloseFilled /></el-icon>
      <h3 class="error-title">检测失败</h3>
      <p class="error-message">{{ task.resultMessage || '检测过程中发生错误，请重试' }}</p>
      <el-button type="primary" @click="handleRetry">重新检测</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 检测结果展示组件
 * 展示检测状态、结果、置信度和热力图
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { DataAnalysis, Loading, WarningFilled, CircleCheckFilled, CircleCloseFilled, View } from '@element-plus/icons-vue'
import type { DetectResponse } from '@types/detect'

/**
 * 组件属性定义
 */
const props = defineProps<{
  /** 检测任务 */
  task: DetectResponse | null
  /** 是否正在检测 */
  isDetecting: boolean
  /** 检测进度 */
  progress: number
}>()

/**
 * 组件事件定义
 */
const emit = defineEmits<{
  (e: 'retry'): void
}>()

/**
 * 格式化时间
 * 
 * @param time 时间字符串
 * @returns 格式化后的时间
 */
function formatTime(time?: string): string {
  if (!time) return '-'
  const date = new Date(time)
  return date.toLocaleString('zh-CN')
}

/**
 * 处理重新检测
 */
function handleRetry() {
  emit('retry')
}
</script>

<style scoped lang="scss">
.detect-result {
  height: 100%;
  
  .empty-state {
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    
    .empty-tip {
      color: $text-secondary;
      font-size: 14px;
      margin-top: 16px;
    }
  }
  
  .detecting-state {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px;
    
    .detecting-animation {
      position: relative;
      width: 100px;
      height: 100px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 24px;
      
      .pulse-ring {
        position: absolute;
        width: 100%;
        height: 100%;
        border-radius: 50%;
        border: 2px solid $primary-color;
        animation: pulse-ring 2s cubic-bezier(0.215, 0.61, 0.355, 1) infinite;
        
        &:nth-child(2) {
          animation-delay: 0.5s;
        }
        
        &:nth-child(3) {
          animation-delay: 1s;
        }
      }
      
      .el-icon {
        z-index: 1;
      }
    }
    
    .detecting-title {
      font-size: 20px;
      font-weight: 500;
      color: $text-primary;
      margin-bottom: 8px;
    }
    
    .detecting-desc {
      font-size: 14px;
      color: $text-secondary;
      margin-bottom: 32px;
    }
    
    .detecting-progress {
      width: 100%;
      max-width: 300px;
    }
  }
  
  .result-state {
    .result-overview {
      text-align: center;
      padding: 24px;
      background: linear-gradient(135deg, rgba($real-color, 0.1) 0%, rgba($real-color, 0.05) 100%);
      border-radius: $card-radius;
      margin-bottom: 24px;
      
      &.is-fake {
        background: linear-gradient(135deg, rgba($fake-color, 0.1) 0%, rgba($fake-color, 0.05) 100%);
      }
      
      .result-icon {
        margin-bottom: 12px;
      }
      
      .result-title {
        font-size: 20px;
        font-weight: 600;
        color: $text-primary;
        margin-bottom: 8px;
      }
      
      .result-message {
        font-size: 14px;
        color: $text-secondary;
      }
    }
    
    .confidence-section {
      background-color: $bg-color;
      border-radius: $card-radius;
      padding: 20px;
      margin-bottom: 24px;

      .confidence-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;

        .label {
          font-size: 14px;
          color: $text-secondary;
          font-weight: 500;
        }

        .value {
          font-size: 24px;
          font-weight: 600;
          color: $real-color;

          &.is-fake {
            color: $fake-color;
          }
        }
      }

      .confidence-bar-wrapper {
        margin-bottom: 12px;

        .confidence-progress {
          :deep(.el-progress__bar) {
            border-radius: 6px;
          }
        }
      }

      .confidence-labels {
        display: flex;
        justify-content: space-between;
        font-size: 12px;
        color: $text-secondary;

        .label-real {
          color: $real-color;
          font-weight: 500;
        }

        .label-fake {
          color: $fake-color;
          font-weight: 500;
        }
      }
    }
    
    .heatmap-section {
      margin-bottom: 24px;
      
      .section-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 500;
        color: $text-primary;
        margin-bottom: 4px;
        
        .el-icon {
          color: $primary-color;
        }
      }
      
      .section-desc {
        font-size: 13px;
        color: $text-secondary;
        margin-bottom: 12px;
      }
      
      .heatmap-container {
        border-radius: $card-radius;
        overflow: hidden;
        border: 1px solid $border-color-light;
        
        img {
          width: 100%;
          display: block;
        }
      }
    }
    
    .task-info {
      :deep(.el-descriptions__label) {
        width: 100px;
      }
    }
  }
  
  .error-state {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 40px;
    
    .error-title {
      font-size: 20px;
      font-weight: 500;
      color: $text-primary;
      margin: 16px 0 8px;
    }
    
    .error-message {
      font-size: 14px;
      color: $text-secondary;
      margin-bottom: 24px;
    }
  }
}

@keyframes pulse-ring {
  0% {
    transform: scale(0.5);
    opacity: 1;
  }
  100% {
    transform: scale(1.2);
    opacity: 0;
  }
}
</style>
