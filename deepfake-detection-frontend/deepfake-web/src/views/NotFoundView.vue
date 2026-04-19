<template>
  <!-- 404页面 -->
  <div class="not-found-page">
    <div class="not-found-content">
      <div class="error-code">404</div>
      <h1 class="error-title">页面未找到</h1>
      <p class="error-desc">抱歉，您访问的页面不存在或已被移除</p>
      <div class="error-actions">
        <el-button type="primary" size="large" @click="goHome">
          <el-icon><HomeFilled /></el-icon>
          返回首页
        </el-button>
        <el-button size="large" @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回上一页
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 404页面
 * 当访问不存在的路由时显示
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { useRouter } from 'vue-router'
import { HomeFilled, ArrowLeft } from '@element-plus/icons-vue'

const router = useRouter()

/**
 * 返回首页
 */
function goHome() {
  router.push('/')
}

/**
 * 返回上一页
 */
function goBack() {
  router.back()
}
</script>

<style scoped lang="scss">
.not-found-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
  
  .not-found-content {
    text-align: center;
    padding: 40px;
    
    .error-code {
      font-size: 120px;
      font-weight: 700;
      color: $primary-color;
      line-height: 1;
      margin-bottom: 20px;
      text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .error-title {
      font-size: 32px;
      font-weight: 600;
      color: $text-primary;
      margin-bottom: 16px;
    }
    
    .error-desc {
      font-size: 16px;
      color: $text-secondary;
      margin-bottom: 32px;
    }
    
    .error-actions {
      display: flex;
      justify-content: center;
      gap: 16px;
      
      .el-button {
        display: flex;
        align-items: center;
        gap: 6px;
      }
    }
  }
}
</style>
