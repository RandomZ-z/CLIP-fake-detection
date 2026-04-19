<template>
  <!-- 关于系统页面 -->
  <div class="about-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>
        <el-icon><InfoFilled /></el-icon>
        关于系统
      </h2>
      <p>了解基于CLIP的伪脸检测系统</p>
    </div>
    
    <!-- 系统介绍 -->
    <el-row :gutter="20">
      <!-- 左侧：系统概述 -->
      <el-col :xs="24" :lg="16">
        <el-card shadow="hover" class="about-card">
          <template #header>
            <div class="card-header">
              <el-icon size="20"><Monitor /></el-icon>
              <span>系统概述</span>
            </div>
          </template>
          
          <div class="about-content">
            <h3>Deepfake Detection System</h3>
            <p class="description">
              本系统是一款基于CLIP（Contrastive Language-Image Pre-training）深度学习模型的伪脸检测工具。
              通过先进的计算机视觉技术和自然语言处理技术相结合，能够高效、准确地识别深度伪造的人脸图像。
            </p>
            
            <el-divider />
            
            <h4>核心技术</h4>
            <div class="tech-stack">
              <el-tag v-for="tech in techStack" :key="tech" size="large" effect="plain">
                {{ tech }}
              </el-tag>
            </div>
            
            <el-divider />
            
            <h4>主要功能</h4>
            <el-timeline>
              <el-timeline-item
                v-for="(feature, index) in features"
                :key="index"
                :type="feature.type"
                :icon="feature.icon"
              >
                <h5>{{ feature.title }}</h5>
                <p>{{ feature.description }}</p>
              </el-timeline-item>
            </el-timeline>
          </div>
        </el-card>
      </el-col>
      
      <!-- 右侧：系统信息 -->
      <el-col :xs="24" :lg="8">
        <el-card shadow="hover" class="info-card">
          <template #header>
            <div class="card-header">
              <el-icon size="20"><Setting /></el-icon>
              <span>系统信息</span>
            </div>
          </template>
          
          <el-descriptions :column="1" border>
            <el-descriptions-item label="系统版本">v1.0.0</el-descriptions-item>
            <el-descriptions-item label="前端框架">Vue 3 + TypeScript</el-descriptions-item>
            <el-descriptions-item label="UI组件库">Element Plus</el-descriptions-item>
            <el-descriptions-item label="后端框架">Spring Boot 3.x</el-descriptions-item>
            <el-descriptions-item label="AI模型">CLIP</el-descriptions-item>
            <el-descriptions-item label="更新时间">2024-01-01</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <div class="contact-info">
            <h4>联系我们</h4>
            <p><el-icon><Message /></el-icon> support@deepfake-detection.com</p>
            <p><el-icon><Link /></el-icon> github.com/deepfake-detection</p>
          </div>
        </el-card>
        
        <!-- 使用指南 -->
        <el-card shadow="hover" class="guide-card mt-20">
          <template #header>
            <div class="card-header">
              <el-icon size="20"><QuestionFilled /></el-icon>
              <span>使用指南</span>
            </div>
          </template>
          
          <el-steps direction="vertical" :active="4">
            <el-step title="上传图片" description="点击或拖拽图片到上传区域" />
            <el-step title="开始检测" description="点击「开始检测」按钮提交任务" />
            <el-step title="等待分析" description="AI模型自动分析图片特征" />
            <el-step title="查看结果" description="获取检测结果和置信度分析" />
          </el-steps>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 技术特点 -->
    <el-card shadow="hover" class="features-card mt-20">
      <template #header>
        <div class="card-header">
          <el-icon size="20"><StarFilled /></el-icon>
          <span>技术特点</span>
        </div>
      </template>
      
      <el-row :gutter="20">
        <el-col v-for="item in advantages" :key="item.title" :xs="24" :sm="12" :md="8">
          <div class="feature-item">
            <div class="feature-icon" :style="{ backgroundColor: item.color }">
              <el-icon :size="32" color="#fff"><component :is="item.icon" /></el-icon>
            </div>
            <h4>{{ item.title }}</h4>
            <p>{{ item.description }}</p>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup lang="ts">
/**
 * 关于系统页面
 * 展示系统介绍、技术栈和使用指南
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { ref } from 'vue'
import { 
  InfoFilled, 
  Monitor, 
  Setting, 
  Message, 
  Link, 
  QuestionFilled, 
  StarFilled,
  PictureFilled,
  Cpu,
  Timer,
  View
} from '@element-plus/icons-vue'

/**
 * 技术栈列表
 */
const techStack = ref([
  'Vue 3',
  'TypeScript',
  'Vite',
  'Element Plus',
  'Pinia',
  'Spring Boot',
  'CLIP',
  'PyTorch'
])

/**
 * 功能特性列表
 */
const features = ref([
  {
    title: '智能检测',
    description: '基于CLIP深度学习模型，自动识别图片中的伪造人脸特征',
    type: 'primary',
    icon: PictureFilled
  },
  {
    title: '高准确率',
    description: '采用先进的对比学习技术，检测准确率达到业界领先水平',
    type: 'success',
    icon: Cpu
  },
  {
    title: '实时分析',
    description: '快速响应，秒级完成图片分析和结果返回',
    type: 'warning',
    icon: Timer
  },
  {
    title: '可视化展示',
    description: '提供热力图展示，直观呈现模型关注的可疑区域',
    type: 'danger',
    icon: View
  }
])

/**
 * 技术优势列表
 */
const advantages = ref([
  {
    title: '深度学习',
    description: '基于大规模预训练模型，具备强大的特征提取能力',
    icon: Cpu,
    color: '#409eff'
  },
  {
    title: '多模态融合',
    description: '结合视觉和语言理解，提升检测的准确性和鲁棒性',
    icon: PictureFilled,
    color: '#67c23a'
  },
  {
    title: '实时处理',
    description: '优化的推理引擎，支持高并发实时检测请求',
    icon: Timer,
    color: '#e6a23c'
  },
  {
    title: '可解释性',
    description: '提供注意力热力图，帮助理解模型的决策依据',
    icon: View,
    color: '#f56c6c'
  },
  {
    title: '易于集成',
    description: 'RESTful API设计，方便与其他系统集成',
    icon: Link,
    color: '#909399'
  },
  {
    title: '持续更新',
    description: '模型持续迭代优化，适应新型伪造技术',
    icon: StarFilled,
    color: '#409eff'
  }
])
</script>

<style scoped lang="scss">
.about-page {
  min-height: 100vh;
  padding: 100px 5% 60px;
  
  .page-header {
    margin-bottom: 40px;
    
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
  
  .about-card,
  .info-card,
  .guide-card,
  .features-card {
    border-radius: 20px;
    border: none;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.06);
    margin-bottom: 28px;
    
    :deep(.el-card__header) {
      padding: 22px 26px;
      border-bottom: 1px solid rgba(0, 0, 0, 0.05);
    }
    
    :deep(.el-card__body) {
      padding: 28px;
    }
    
    .card-header {
      display: flex;
      align-items: center;
      gap: 10px;
      
      .el-icon {
        color: #667eea;
      }
      
      span {
        font-size: 17px;
        font-weight: 600;
        color: #1a1a1a;
      }
    }
  }
  
  .about-content {
    h3 {
      font-size: 24px;
      font-weight: 700;
      color: #1a1a1a;
      margin-bottom: 14px;
    }
    
    .description {
      font-size: 16px;
      line-height: 1.85;
      color: #555;
    }
    
    h4 {
      font-size: 17px;
      font-weight: 600;
      color: #1a1a1a;
      margin: 24px 0 16px;
    }
    
    .tech-stack {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    
    :deep(.el-timeline-item__node) {
      background-color: #667eea;
    }
    
    :deep(.el-timeline-item__content) {
      h5 {
        font-size: 15px;
        font-weight: 600;
        color: #1a1a1a;
        margin-bottom: 4px;
      }
      
      p {
        font-size: 13px;
        color: #888;
        line-height: 1.6;
      }
    }
  }
  
  .contact-info {
    h4 {
      font-size: 17px;
      font-weight: 600;
      color: #1a1a1a;
      margin-bottom: 14px;
    }
    
    p {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 14px;
      color: #555;
      margin-bottom: 10px;
      
      .el-icon {
        color: #667eea;
      }
    }
  }
  
  .feature-item {
    text-align: center;
    padding: 28px 20px;
    
    .feature-icon {
      width: 68px;
      height: 68px;
      border-radius: 18px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 18px;
    }
    
    h4 {
      font-size: 17px;
      font-weight: 600;
      color: #1a1a1a;
      margin-bottom: 10px;
    }
    
    p {
      font-size: 14px;
      color: #777;
      line-height: 1.6;
    }
  }
}
</style>
