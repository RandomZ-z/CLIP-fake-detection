<template>
  <!-- 页面布局组件 -->
  <div class="layout-wrapper">
    <!-- 顶部导航栏 - 毛玻璃效果融合设计 -->
    <header class="layout-header" :class="{ 'scrolled': isScrolled }">
      <nav class="header-nav">
        <!-- Logo区域 -->
        <div class="logo" @click="$router.push('/')">
          <el-icon size="24"><Monitor /></el-icon>
          <span class="logo-text">Deepfake Detection</span>
        </div>
        
        <!-- 导航菜单 -->
        <div class="nav-menu" :class="{ 'active': mobileMenuOpen }">
          <router-link 
            v-for="item in menuItems" 
            :key="item.path"
            :to="item.path" 
            class="nav-item"
            @click="mobileMenuOpen = false"
          >
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.label }}</span>
          </router-link>
        </div>
        
        <!-- 右侧操作区 -->
        <div class="header-actions">
          <el-button 
            type="primary" 
            round 
            size="small"
            class="detect-btn"
            @click="$router.push('/detect')"
          >
            <el-icon><Search /></el-icon>
            开始检测
          </el-button>
          
          <!-- 移动端菜单按钮 -->
          <button class="mobile-toggle" @click="mobileMenuOpen = !mobileMenuOpen">
            <span></span>
            <span></span>
            <span></span>
          </button>
        </div>
      </nav>
    </header>
    
    <!-- 主内容区域 - 全宽无边界 -->
    <main class="layout-main">
      <router-view />
    </main>
    
    <!-- 底部版权 - 与页面融合 -->
    <footer class="layout-footer">
      <div class="footer-content">
        <div class="footer-links">
          <a href="#" @click.prevent="$router.push('/about')">关于我们</a>
          <span class="divider">·</span>
          <a href="#">隐私政策</a>
          <span class="divider">·</span>
          <a href="#">使用条款</a>
          <span class="divider">·</span>
          <a href="#">联系我们</a>
        </div>
        <p class="copyright">© 2026 Deepfake Detection System · 基于CLIP的伪脸检测</p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
/**
 * 页面布局组件
 * 全宽无边框设计，导航栏采用毛玻璃效果与内容无缝融合
 * 
 * @author Deepfake Detection Team
 * @version 3.0.0
 */

import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { Monitor, HomeFilled, Search, Clock, InfoFilled } from '@element-plus/icons-vue'

const route = useRoute()

// 状态管理
const isScrolled = ref(false)
const mobileMenuOpen = ref(false)

// 菜单项配置
const menuItems = [
  { path: '/home', label: '首页', icon: 'HomeFilled' },
  { path: '/detect', label: '伪脸检测', icon: 'Search' },
  { path: '/history', label: '检测历史', icon: 'Clock' },
  { path: '/about', label: '关于系统', icon: 'InfoFilled' }
]

/**
 * 处理滚动事件
 * 控制导航栏样式变化
 */
function handleScroll() {
  isScrolled.value = window.scrollY > 50
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})
</script>

<style scoped lang="scss">
.layout-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: #fafafa;
}

/* ==================== 导航栏 - 毛玻璃融合设计 ==================== */
.layout-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  padding: 16px 40px;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  
  // 初始状态：完全透明
  background: transparent;
  
  // 滚动后状态：轻微毛玻璃效果
  &.scrolled {
    padding: 12px 40px;
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(20px) saturate(180%);
    -webkit-backdrop-filter: blur(20px) saturate(180%);
    border-bottom: 1px solid rgba(0, 0, 0, 0.05);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
  }
  
  .header-nav {
    max-width: 1600px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  
  .logo {
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    transition: transform 0.3s ease;
    
    &:hover {
      transform: scale(1.02);
    }
    
    .el-icon {
      color: #667eea;
    }
    
    .logo-text {
      font-size: 18px;
      font-weight: 700;
      color: #1a1a1a;
      letter-spacing: -0.5px;
      
      // 非滚动时白色文字（在Hero区域上）
      .layout-header:not(.scrolled) & {
        color: white;
      }
    }
  }
  
  .nav-menu {
    display: flex;
    align-items: center;
    gap: 6px;
    
    .nav-item {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 10px 18px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 500;
      text-decoration: none;
      transition: all 0.3s ease;
      position: relative;
      
      // 非滚动时样式
      .layout-header:not(.scrolled) & {
        color: rgba(255, 255, 255, 0.9);
        
        &:hover,
        &.router-link-active {
          color: white;
          background: rgba(255, 255, 255, 0.15);
          backdrop-filter: blur(10px);
        }
        
        &.router-link-active::after {
          content: '';
          position: absolute;
          bottom: 6px;
          left: 50%;
          transform: translateX(-50%);
          width: 20px;
          height: 2px;
          background: white;
          border-radius: 1px;
        }
      }
      
      // 滚动后样式
      .layout-header.scrolled & {
        color: #555;
        
        &:hover {
          color: #667eea;
          background: rgba(102, 126, 234, 0.08);
        }
        
        &.router-link-active {
          color: #667eea;
          background: rgba(102, 126, 234, 0.1);
          
          &::after {
            content: '';
            position: absolute;
            bottom: 6px;
            left: 50%;
            transform: translateX(-50%);
            width: 20px;
            height: 2px;
            background: linear-gradient(90deg, #667eea, #764ba2);
            border-radius: 1px;
          }
        }
      }
      
      .el-icon {
        font-size: 16px;
      }
    }
  }
  
  .header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .detect-btn {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      border: none;
      font-weight: 600;
      letter-spacing: 0.3px;
      box-shadow: 0 4px 15px rgba(102, 126, 234, 0.35);
      transition: all 0.3s ease;
      
      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.45);
      }
    }
    
    .mobile-toggle {
      display: none;
      flex-direction: column;
      justify-content: space-between;
      width: 28px;
      height: 20px;
      background: none;
      border: none;
      cursor: pointer;
      padding: 0;
      
      span {
        display: block;
        height: 2px;
        background: currentColor;
        border-radius: 2px;
        transition: all 0.3s ease;
      }
      
      .layout-header:not(.scrolled) & {
        color: white;
      }
      
      .layout-header.scrolled & {
        color: #333;
      }
    }
  }
}

/* ==================== 主内容区 - 全宽无边界 ==================== */
.layout-main {
  flex: 1;
  width: 100%;
  // 无边距、无限制，让子组件自己控制
}

/* ==================== 底部 - 融合式设计 ==================== */
.layout-footer {
  width: 100%;
  padding: 48px 60px;
  background: linear-gradient(180deg, #fafafa 0%, #f0f2f5 100%);
  border-top: 1px solid rgba(0, 0, 0, 0.04);
  
  .footer-content {
    max-width: 1400px;
    margin: 0 auto;
    text-align: center;
  }
  
  .footer-links {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 16px;
    margin-bottom: 20px;
    
    a {
      color: #666;
      text-decoration: none;
      font-size: 14px;
      transition: color 0.3s ease;
      
      &:hover {
        color: #667eea;
      }
    }
    
    .divider {
      color: #ddd;
    }
  }
  
  .copyright {
    font-size: 13px;
    color: #999;
  }
}

/* ==================== 响应式设计 ==================== */
@media (max-width: 900px) {
  .layout-header {
    padding: 12px 24px;
    
    &.scrolled {
      padding: 10px 24px;
    }
  }
  
  .nav-menu {
    position: fixed;
    top: 70px;
    left: 0;
    right: 0;
    background: rgba(255, 255, 255, 0.98);
    backdrop-filter: blur(20px);
    flex-direction: column;
    padding: 20px;
    gap: 8px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
    transform: translateY(-120%);
    opacity: 0;
    visibility: hidden;
    transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
    
    &.active {
      transform: translateY(0);
      opacity: 1;
      visibility: visible;
    }
    
    .nav-item {
      width: 100%;
      justify-content: center;
      padding: 14px;
      color: #333 !important;
      
      &:hover,
      &.router-link-active {
        background: rgba(102, 126, 234, 0.08) !important;
        color: #667eea !important;
      }
    }
  }
  
  .header-actions {
    .detect-btn {
      display: none;
    }
    
    .mobile-toggle {
      display: flex !important;
    }
  }
  
  .layout-footer {
    padding: 36px 24px;
    
    .footer-links {
      flex-wrap: wrap;
      gap: 12px;
    }
  }
}
</style>
