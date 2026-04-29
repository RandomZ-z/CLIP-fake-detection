<template>
  <!-- 主页 Landing Page - 全宽无边框融合式设计 -->
  <div class="home-page">
    <!-- Hero 大屏区域 -->
    <section class="hero-section">
      <div class="hero-bg">
        <div class="gradient-orb orb-1"></div>
        <div class="gradient-orb orb-2"></div>
        <div class="grid-pattern"></div>
        <div class="noise-overlay"></div>
      </div>
      
      <div class="hero-container">
        <div class="hero-content">
          <div class="hero-badge">
            <span class="badge-dot"></span>
            基于 CLIP 深度学习模型驱动
          </div>
          
          <h1 class="hero-title">
            <span class="title-line">智能识别</span>
            <span class="title-highlight">深度伪造人脸</span>
          </h1>
          
          <p class="hero-description">
            采用最先进的对比语言-图像预训练技术（CLIP），精准识别 AI 生成的伪造人脸图像。
            保护您的数字安全，让虚假无所遁形。
          </p>
          
          <div class="hero-actions">
            <button class="btn-primary" @click="$router.push('/detect')">
              <el-icon><Search /></el-icon>
              立即检测图片
              <span class="btn-arrow">→</span>
            </button>
            <button class="btn-secondary" @click="scrollToSection('features')">
              了解更多
              <span class="btn-arrow-down">↓</span>
            </button>
          </div>
          
          <div class="hero-stats">
            <div class="stat-item">
              <span class="stat-value">99.2%</span>
              <span class="stat-label">检测准确率</span>
            </div>
            <div class="stat-divider"></div>
            <div class="stat-item">
              <span class="stat-value">&lt;3s</span>
              <span class="stat-label">平均响应时间</span>
            </div>
            <div class="stat-divider"></div>
            <div class="stat-item">
              <span class="stat-value">100万+</span>
              <span class="stat-label">已检测图片</span>
            </div>
          </div>
        </div>
        
        <!-- Hero 可视化卡片 -->
        <div class="hero-visual">
          <div class="visual-card card-left">
            <div class="card-header-bar">
              <span class="bar-dot red"></span>
              <span class="bar-dot yellow"></span>
              <span class="bar-dot green"></span>
            </div>
            <div class="card-content">
              <!-- 上半部分: 伪造检测结果 -->
              <div class="analysis-result fake">
                <div class="result-indicator warning"></div>
                <span>⚠️ 检测到伪造痕迹</span>
                <div class="confidence-bar">
                  <div class="confidence-fill fake-fill" style="width: 94.7%"></div>
                </div>
                <span class="confidence-text">置信度: 94.7%</span>
              </div>

              <!-- 下半部分: 真实人脸检测结果 -->
              <div class="analysis-result real">
                <div class="result-indicator success"></div>
                <span>✅ 检测到真实人脸</span>
                <div class="confidence-bar real-bar">
                  <div class="confidence-fill real-fill" style="width: 96.2%"></div>
                </div>
                <span class="confidence-text">置信度: 96.2%</span>
              </div>
            </div>
          </div>
          
          <div class="visual-card card-right">
            <div class="card-header-bar">
              <span class="bar-dot red"></span>
              <span class="bar-dot yellow"></span>
              <span class="bar-dot green"></span>
            </div>
            <div class="card-content">
              <div class="capability-header">
                <el-icon :size="18" color="#667eea"><Cpu /></el-icon>
                <span class="capability-title">AI 检测能力</span>
              </div>

              <div class="capability-grid">
                <div class="capability-item" v-for="(item, index) in detectionCapabilities" :key="index"
                     :style="{ animationDelay: `${index * 0.1}s` }">
                  <div class="capability-icon-wrap" :style="{ background: item.bgGradient }">
                    <component :is="item.icon" :size="16" color="#fff" />
                  </div>
                  <div class="capability-info">
                    <span class="capability-name">{{ item.name }}</span>
                    <div class="capability-status">
                      <span class="status-dot active"></span>
                      <span class="status-text">已启用</span>
                    </div>
                  </div>
                </div>
              </div>

              <div class="capability-footer">
                <div class="footer-stat">
                  <span class="stat-number">6</span>
                  <span class="stat-label">种检测模式</span>
                </div>
                <div class="footer-badge">
                  <el-icon :size="12"><CircleCheckFilled /></el-icon>
                  <span>全场景覆盖</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 底部波浪过渡 -->
      <div class="wave-transition">
        <svg viewBox="0 0 1440 120" preserveAspectRatio="none">
          <path d="M0,64 C360,120 720,0 1080,80 C1260,110 1380,90 1440,64 L1440,120 L0,120 Z" fill="#ffffff"/>
        </svg>
      </div>
    </section>

    <!-- 功能特性区域 - 渐变过渡 -->
    <section id="features" class="features-section">
      <div class="features-container">
        <div class="section-header">
          <span class="section-tag">核心功能</span>
          <h2 class="section-title">为什么选择我们的检测系统？</h2>
          <p class="section-subtitle">
            融合前沿 AI 技术与严谨的学术研究，为您提供企业级的深度伪造检测能力
          </p>
        </div>
        
        <div class="features-grid">
          <div class="feature-card" v-for="(feature, index) in features" :key="index"
               :style="{ animationDelay: `${index * 0.1}s` }">
            <div class="feature-icon" :style="{ background: feature.gradient }">
              <component :is="feature.icon" :size="28" color="#fff" />
            </div>
            <h3 class="feature-title">{{ feature.title }}</h3>
            <p class="feature-desc">{{ feature.description }}</p>
            <div class="feature-tags">
              <span v-for="tag in feature.tags" :key="tag" class="tag">{{ tag }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 工作原理区域 - 无缝渐变背景 -->
    <section class="process-section">
      <div class="process-bg-shape"></div>
      <div class="process-container">
        <div class="section-header light">
          <span class="section-tag outline">工作原理</span>
          <h2 class="section-title">三步完成智能检测</h2>
          <p class="section-subtitle">
            简单易用的操作流程，无需专业知识即可快速识别伪造内容
          </p>
        </div>
        
        <div class="process-timeline">
          <div class="process-step" v-for="(step, index) in processSteps" :key="index">
            <div class="step-number-wrapper">
              <div class="step-number">{{ String(index + 1).padStart(2, '0') }}</div>
            </div>
            <div class="step-content">
              <div class="step-icon-wrapper">
                <component :is="step.icon" :size="32" color="#667eea" />
              </div>
              <h4 class="step-title">{{ step.title }}</h4>
              <p class="step-desc">{{ step.description }}</p>
            </div>
            <div v-if="index < processSteps.length - 1" class="step-connector">
              <svg width="24" height="60" viewBox="0 0 24 60">
                <path d="M12 0 L12 50 M8 46 L12 54 L16 46" stroke="url(#connector-gradient)" stroke-width="2" fill="none"/>
                <defs>
                  <linearGradient id="connector-gradient" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#667eea"/>
                    <stop offset="100%" stop-color="#c4c4c4"/>
                  </linearGradient>
                </defs>
              </svg>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 技术优势区域 - 深色全宽 -->
    <section class="tech-section">
      <div class="tech-container">
        <div class="tech-layout">
          <div class="tech-info">
            <span class="section-tag dark">技术架构</span>
            <h2 class="section-title left-align">
              基于 CLIP 的<br/>
              <span class="text-gradient">多模态深度学习</span>
            </h2>
            <p class="tech-desc">
              我们的系统采用 OpenAI 开发的 CLIP（Contrastive Language-Image Pre-training）模型作为核心引擎。
              通过对比学习的方式，模型能够同时理解视觉内容和语义信息，
              从而更准确地识别人脸图像中的细微伪造痕迹。
            </p>
            
            <div class="tech-list">
              <div class="tech-list-item" v-for="(item, index) in techItems" :key="index">
                <el-icon color="#67c23a"><CircleCheckFilled /></el-icon>
                <span>{{ item }}</span>
              </div>
            </div>
            
            <button class="tech-btn" @click="$router.push('/about')">
              了解技术细节
              <span>→</span>
            </button>
          </div>
          
          <div class="tech-visual">
            <div class="architecture-diagram">
              <div class="arch-layer input-layer">
                <span class="layer-label">输入层</span>
                <div class="layer-box">
                  <el-icon><PictureFilled /></el-icon>
                  <span>待检测图像</span>
                </div>
              </div>
              
              <div class="arch-arrow">
                <el-icon size="20"><Bottom /></el-icon>
              </div>
              
              <div class="arch-layer model-layer">
                <span class="layer-label">CLIP 模型</span>
                <div class="layer-boxes">
                  <div class="model-box vision">
                    <span>Vision Encoder</span>
                    <span class="box-sub">图像特征提取</span>
                  </div>
                  <div class="model-box text">
                    <span>Text Encoder</span>
                    <span class="box-sub">语义理解</span>
                  </div>
                </div>
              </div>
              
              <div class="arch-arrow">
                <el-icon size="20"><Bottom /></el-icon>
              </div>
              
              <div class="arch-layer output-layer">
                <span class="layer-label">输出层</span>
                <div class="layer-box result">
                  <span>检测结果 + 置信度</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 数据统计区域 - CardSwap 卡片交换效果 -->
    <section class="stats-section">
      <div class="stats-glow glow-1"></div>
      <div class="stats-glow glow-2"></div>
      <div class="stats-circle-bridge"></div>
      <div class="stats-container">
        <div class="stats-content-wrapper">
          <!-- 左侧文字说明 -->
          <div class="stats-text-content">
            <h2 class="stats-main-title">值得信赖的检测能力</h2>
            <p class="stats-main-desc">
              Reliable and trusted professional testing capabilities
            </p>
            <p class="stats-sub-desc">
              采用先进的 CLIP 多模态模型，经过数百万样本训练，
              具备卓越的深度伪造人脸检测能力。
            </p>
            <div class="stats-features-list">
              <div class="feature-item">
                <span class="feature-icon">🎯</span>
                <span class="feature-text">高精度检测</span>
              </div>
              <div class="feature-item">
                <span class="feature-icon">⚡</span>
                <span class="feature-text">快速响应</span>
              </div>
              <div class="feature-item">
                <span class="feature-icon">🔒</span>
                <span class="feature-text">可靠安全</span>
              </div>
            </div>
          </div>

          <!-- 右侧卡片堆叠 -->
          <div class="stats-cardswap-wrapper">
            <CardSwap
              :card-distance="40"
              :vertical-distance="50"
              :delay="4000"
              :pause-on-hover="true"
              :skew-amount="6"
              easing="elastic"
              :children="statsCards"
              :width="420"
              :height="420"
            >
              <template #card-0>
                <div class="stat-card cardswap-card">
                  <div class="card-header">
                    <div class="stat-icon-wrap" :style="{ background: statsData[0].bgColor }">
                      <component :is="statsData[0].icon" :size="32" :color="statsData[0].color" />
                    </div>
                    <span class="card-tag accuracy">Accurate 精准</span>
                  </div>
                  <div class="card-body">
                    <div class="stat-number">{{ statsData[0].value }}</div>
                    <div class="stat-label-large">{{ statsData[0].label }}</div>
                    <p class="stat-desc">{{ statsData[0].description }}</p>
                  </div>
                </div>
              </template>
              <template #card-1>
                <div class="stat-card cardswap-card">
                  <div class="card-header">
                    <div class="stat-icon-wrap" :style="{ background: statsData[1].bgColor }">
                      <component :is="statsData[1].icon" :size="32" :color="statsData[1].color" />
                    </div>
                    <span class="card-tag speed">Fast 快速</span>
                  </div>
                  <div class="card-body">
                    <div class="stat-number">{{ statsData[1].value }}</div>
                    <div class="stat-label-large">{{ statsData[1].label }}</div>
                    <p class="stat-desc">{{ statsData[1].description }}</p>
                  </div>
                </div>
              </template>
              <template #card-2>
                <div class="stat-card cardswap-card">
                  <div class="card-header">
                    <div class="stat-icon-wrap" :style="{ background: statsData[2].bgColor }">
                      <component :is="statsData[2].icon" :size="32" :color="statsData[2].color" />
                    </div>
                    <span class="card-tag reliable">Reliable 可靠</span>
                  </div>
                  <div class="card-body">
                    <div class="stat-number">{{ statsData[2].value }}</div>
                    <div class="stat-label-large">{{ statsData[2].label }}</div>
                    <p class="stat-desc">{{ statsData[2].description }}</p>
                  </div>
                </div>
              </template>
            </CardSwap>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA 行动召唤区域 - 全宽渐变 -->
    <section class="cta-section">
      <div class="cta-bg-effects">
        <div class="cta-circle c1"></div>
        <div class="cta-circle c2"></div>
        <div class="cta-circle c3"></div>
      </div>
      <div class="cta-container">
        <div class="cta-content">
          <h2 class="cta-title">准备好保护您的数字安全了吗？</h2>
          <p class="cta-desc">
            立即体验基于 CLIP 的先进伪脸检测系统，
            让 AI 伪造内容无处遁形。
          </p>
          <div class="cta-buttons">
            <button class="cta-btn-primary" @click="$router.push('/detect')">
              开始免费检测
              <el-icon class="btn-icon"><ArrowRight /></el-icon>
            </button>
            <button class="cta-btn-outline" @click="$router.push('/history')">
              查看检测历史
            </button>
          </div>
          <p class="cta-note">
            无需注册 · 即刻使用 · 完全免费
          </p>
        </div>
      </div>
    </section>

    <!-- 底部渐变模糊效果 -->
    <div class="gradual-blur-bottom">
      <div
        v-for="i in 5"
        :key="i"
        class="blur-layer"
        :style="getBlurLayerStyle(i)"
      ></div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 主页组件
 * 全宽无边框融合式 Landing Page 设计
 * 
 * @author Deepfake Detection Team
 * @version 3.0.0
 */

import { ref } from 'vue'
import CardSwap from '@/components/CardSwap.vue'
import {
  Search,
  PictureFilled,
  Cpu,
  Timer,
  View,
  Lock,
  CircleCheckFilled,
  Bottom,
  ArrowRight,
  Monitor,
  DataAnalysis,
  Lightning,
  TrendCharts
} from '@element-plus/icons-vue'

/**
 * 功能特性数据
 */
const features = ref([
  {
    icon: Cpu,
    title: 'AI 深度学习',
    description: '采用 CLIP 多模态预训练模型，通过大规模图文对比学习，具备强大的伪造特征识别能力。',
    tags: ['CLIP', 'PyTorch', 'GPU加速'],
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  },
  {
    icon: Timer,
    title: '极速响应',
    description: '优化的推理管道和模型压缩技术，确保在保证准确率的同时实现秒级响应速度。',
    tags: ['<3s响应', '并发处理'],
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
  },
  {
    icon: Monitor,
    title: '多场景覆盖',
    description: '支持人脸伪造、深度伪造、换脸等多种AI生成内容的智能检测，全面保护数字安全。',
    tags: ['6种模式', '全场景'],
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
  }
])

/**
 * AI检测能力数据 - 用于首页右侧卡片展示
 */
const detectionCapabilities = ref([
  {
    icon: PictureFilled,
    name: '人脸伪造',
    bgGradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  },
  {
    icon: View,
    name: '深度伪造',
    bgGradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
  },
  {
    icon: Cpu,
    name: 'AI生成图',
    bgGradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
  },
  {
    icon: DataAnalysis,
    name: '图像篡改',
    bgGradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)'
  },
  {
    icon: Lock,
    name: '身份冒充',
    bgGradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)'
  },
  {
    icon: Lightning,
    name: '表情操控',
    bgGradient: 'linear-gradient(135deg, #30cfd0 0%, #330867 100%)'
  }
])

/**
 * 工作流程步骤
 */
const processSteps = ref([
  {
    icon: PictureFilled,
    title: '上传图片',
    description: '支持拖拽或点击上传，兼容 JPG、PNG、WebP 等常见格式，单张最大支持 10MB。'
  },
  {
    icon: DataAnalysis,
    title: 'AI 分析',
    description: 'CLIP 模型自动提取图像特征，与真实人脸数据库进行多维度比对分析。'
  },
  {
    icon: View,
    title: '查看结果',
    description: '获得详细的检测报告，包括真伪判断、置信度分数。'
  }
])

/**
 * 技术特点列表
 */
const techItems = ref([
  'OpenAI CLIP 预训练模型',
  '多尺度特征融合网络',
  '对抗样本鲁棒性优化',
  '实时流式推理引擎',
  '端到端加密传输'
])

/**
 * 统计数据
 */
const statsData = ref([
  {
    icon: TrendCharts,
    value: '99.2%',
    label: '检测准确率',
    description: '在多个公开基准测试集上的平均表现',
    color: '#409eff',
    bgColor: 'rgba(64, 158, 255, 0.1)'
  },
  {
    icon: Lightning,
    value: '<3秒',
    label: '平均耗时',
    description: '从上传到返回结果的平均处理时间',
    color: '#67c23a',
    bgColor: 'rgba(103, 194, 58, 0.1)'
  },
  {
    icon: DataAnalysis,
    value: '500万+',
    label: '测试样本',
    description: '用于模型训练和验证的图像数量',
    color: '#e6a23c',
    bgColor: 'rgba(230, 162, 60, 0.1)'
  }
])

/**
 * CardSwap 卡片配置
 */
const statsCards = ref([
  { customClass: 'stat-card-swap' },
  { customClass: 'stat-card-swap' },
  { customClass: 'stat-card-swap' }
])

/**
 * 滚动到指定区域
 * 
 * @param sectionId 区域ID
 */
function scrollToSection(sectionId: string) {
  const element = document.getElementById(sectionId)
  if (element) {
    element.scrollIntoView({ behavior: 'smooth' })
  }
}

/**
 * 计算渐变模糊层的样式
 * 
 * @param index 层级索引 (1-5)
 * @returns 样式对象
 */
function getBlurLayerStyle(index: number) {
  const divCount = 2
  const increment = 100 / divCount
  const p1 = Math.round((increment * index - increment) * 10) / 10
  const p2 = Math.round(increment * index * 10) / 10
  const p3 = Math.round((increment * index + increment) * 10) / 10
  const p4 = Math.round((increment * index + increment * 2) * 10) / 10

  let gradient = `transparent ${p1}%, black ${p2}%`
  if (p3 <= 100) gradient += `, black ${p3}%`
  if (p4 <= 100) gradient += `, transparent ${p4}%`

  // 使用 bezier 曲线计算模糊值
  const progress = index / divCount
  const bezierProgress = progress * progress * (3 - 2 * progress)
  const blurValue = 0.0625 * (bezierProgress * divCount + 1) * 2

  return {
    position: 'absolute' as const,
    inset: '0',
    maskImage: `linear-gradient(to bottom, ${gradient})`,
    WebkitMaskImage: `linear-gradient(to bottom, ${gradient})`,
    backdropFilter: `blur(${blurValue.toFixed(3)}rem)`,
    WebkitBackdropFilter: `blur(${blurValue.toFixed(3)}rem)`,
    opacity: 1
  }
}
</script>

<style scoped lang="scss">
.home-page {
  background: transparent;
}

/* ==================== Hero Section - 全屏沉浸式 ==================== */
.hero-section {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  padding: 140px 5% 100px;
  overflow: hidden;
  
  .hero-bg {
    position: absolute;
    inset: 0;
    
    .gradient-orb {
      position: absolute;
      border-radius: 50%;
      filter: blur(100px);
      opacity: 0.6;
      
      &.orb-1 {
        width: 800px;
        height: 800px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        top: -300px;
        right: -200px;
        animation: float-slow 15s ease-in-out infinite;
      }
      
      &.orb-2 {
        width: 500px;
        height: 500px;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        bottom: -150px;
        left: -100px;
        animation: float-slow 18s ease-in-out infinite reverse;
      }
    }
    
    .grid-pattern {
      position: absolute;
      inset: 0;
      background-image: 
        linear-gradient(rgba(255,255,255,.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,.04) 1px, transparent 1px);
      background-size: 80px 80px;
    }
    
    .noise-overlay {
      position: absolute;
      inset: 0;
      opacity: 0.03;
      background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
    }
  }
  
  .hero-container {
    position: relative;
    z-index: 1;
    width: 100%;
    max-width: 1600px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    gap: 60px;
  }
  
  .hero-content {
    flex: 1;
    min-width: 0;
    
    .hero-badge {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 10px 20px;
      background: rgba(0, 0, 0, 0.25);
      backdrop-filter: blur(20px);
      border: 1px solid rgba(255, 255, 255, 0.15);
      border-radius: 30px;
      font-size: 14px;
      font-weight: 500;
      color: white;
      margin-bottom: 28px;
      
      .badge-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #4ade80;
        animation: pulse-dot 2s infinite;
        box-shadow: 0 0 12px rgba(74, 222, 128, 0.6);
      }
    }
    
    .hero-title {
      font-size: clamp(42px, 6vw, 72px);
      font-weight: 800;
      line-height: 1.08;
      margin-bottom: 28px;
      letter-spacing: -2.5px;
      
      .title-line {
        display: block;
        color: #a8c7ff;
      }
      
      .title-highlight {
        display: block;
        color: #7eb8ff;
      }
    }
    
    .hero-description {
      font-size: clamp(16px, 1.5vw, 19px);
      line-height: 1.75;
      color: #667eea;
      margin-bottom: 40px;
      max-width: 520px;
      font-weight: 400;
    }
    
    .hero-actions {
      display: flex;
      gap: 16px;
      margin-bottom: 52px;
      flex-wrap: wrap;
      
      .btn-primary {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        padding: 18px 36px;
        font-size: 17px;
        font-weight: 600;
        background: linear-gradient(135deg, #fff 0%, #e8eaff 100%);
        color: #667eea;
        border: none;
        border-radius: 14px;
        cursor: pointer;
        box-shadow: 0 12px 35px rgba(102, 126, 234, 0.4);
        transition: all 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94);
        
        &:hover {
          transform: translateY(-3px) scale(1.02);
          box-shadow: 0 18px 50px rgba(102, 126, 234, 0.5);
        }
        
        .btn-arrow {
          transition: transform 0.3s;
        }
        
        &:hover .btn-arrow {
          transform: translateX(5px);
        }
      }
      
      .btn-secondary {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        padding: 18px 36px;
        font-size: 17px;
        font-weight: 600;
        background: linear-gradient(135deg, #fff 0%, #e8eaff 100%);
        color: #667eea;
        border: none;
        border-radius: 14px;
        cursor: pointer;
        box-shadow: 0 12px 35px rgba(102, 126, 234, 0.4);
        transition: all 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94);
        
        &:hover {
          transform: translateY(-3px) scale(1.02);
          box-shadow: 0 18px 50px rgba(102, 126, 234, 0.5);
        }
        
        .btn-arrow-down {
          transition: transform 0.3s;
        }
        
        &:hover .btn-arrow-down {
          transform: translateX(5px);
        }
      }
    }
    
    .hero-stats {
      display: flex;
      align-items: center;
      gap: 36px;
      padding: 30px 48px 32px;
      background: rgba(255, 255, 255, 0.13);
      backdrop-filter: blur(30px);
      border: 1px solid rgba(255, 255, 255, 0.2);
      border-radius: 22px;
      max-width: fit-content;
      
      .stat-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 8px 16px 6px;
        min-width: 100px;
        
        .stat-value {
          font-size: 28px;
          font-weight: 700;
          color: white;
          text-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
          line-height: 1.2;
        }
        
        .stat-label {
          font-size: 13px;
          color: #5570c8;
          margin-top: 5px;
          white-space: nowrap;
          line-height: 1.3;
        }
      }
      
      .stat-divider {
        width: 1px;
        height: 56px;
        background: linear-gradient(to bottom, transparent, rgba(255, 255, 255, 0.26), transparent);
        flex-shrink: 0;
      }
    }
  }
  
  .hero-visual {
    flex: 0.85;
    display: flex;
    gap: 24px;
    justify-content: center;
    
    .visual-card {
      width: 280px;
      background: rgba(255, 255, 255, 0.95);
      border-radius: 20px;
      box-shadow: 0 25px 70px rgba(0, 0, 0, 0.15);
      overflow: hidden;
      backdrop-filter: blur(20px);
      
      .card-header-bar {
        display: flex;
        gap: 7px;
        padding: 16px 20px;
        background: #f8f9fa;
        
        .bar-dot {
          width: 11px;
          height: 11px;
          border-radius: 50%;
          
          &.red { background: #ff5f57; }
          &.yellow { background: #ffbd2e; }
          &.green { background: #28ca41; }
        }
      }
      
      .card-content {
        padding: 24px;
      }
      
      &.card-left {
        animation: float-up 5s ease-in-out infinite;
        
        .analysis-result {
          padding: 18px;
          border-radius: 14px;
          margin-bottom: 16px;

          &:last-child {
            margin-bottom: 0;
          }
          
          &.fake {
            background: linear-gradient(135deg, #fff5f5 0%, #ffe8e8 100%);
            border: 1px solid #ffd0d0;

            .result-indicator {
              width: 12px;
              height: 12px;
              border-radius: 50%;
              background: #f56c6c;
              display: inline-block;
              margin-right: 8px;
              animation: pulse-dot 1.5s infinite;
              box-shadow: 0 0 10px rgba(245, 108, 108, 0.5);
            }

            span {
              font-weight: 600;
              color: #f56c6c;
              font-size: 14px;
            }

            .confidence-bar {
              height: 10px;
              background: #ffe0e0;
              border-radius: 5px;
              margin: 14px 0 8px;
              overflow: hidden;

              .confidence-fill {
                height: 100%;
                background: linear-gradient(90deg, #f56c6c, #ff8a80);
                border-radius: 5px;
                animation: fill-progress 2.5s ease-out forwards;
              }
            }

            .confidence-text {
              font-size: 12px;
              color: #999;
            }
          }

          &.real {
            background: linear-gradient(135deg, #f0fff0 0%, #e8ffe8 100%);
            border: 1px solid #b3e6b3;

            .result-indicator {
              width: 12px;
              height: 12px;
              border-radius: 50%;
              background: #67c23a;
              display: inline-block;
              margin-right: 8px;
              animation: pulse-dot-success 1.5s infinite;
              box-shadow: 0 0 10px rgba(103, 194, 58, 0.5);
            }

            span {
              font-weight: 600;
              color: #67c23a;
              font-size: 14px;
            }

            .confidence-bar {
              height: 10px;
              background: #e0f5e0;
              border-radius: 5px;
              margin: 14px 0 8px;
              overflow: hidden;

              .confidence-fill {
                height: 100%;
                background: linear-gradient(90deg, #67c23a, #85ce61);
                border-radius: 5px;
                animation: fill-progress 2.5s ease-out forwards;
              }
            }

            .confidence-text {
              font-size: 12px;
              color: #999;
            }
          }
        }
      }
      
      &.card-right {
        animation: float-up 5s ease-in-out infinite 0.6s;

        .capability-header {
          display: flex;
          align-items: center;
          gap: 10px;
          margin-bottom: 20px;
          padding-bottom: 14px;
          border-bottom: 1px solid #f0f0f0;

          .capability-title {
            font-size: 15px;
            font-weight: 700;
            color: #1a1a1a;
            letter-spacing: -0.3px;
          }
        }

        .capability-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 10px;
          margin-bottom: 18px;

          .capability-item {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 12px;
            background: linear-gradient(135deg, #f8f9ff 0%, #f5f7fa 100%);
            border-radius: 10px;
            border: 1px solid rgba(102, 126, 234, 0.08);
            transition: all 0.3s ease;
            animation: fade-in-up 0.5s ease backwards;

            &:hover {
              transform: translateY(-2px);
              box-shadow: 0 4px 14px rgba(102, 126, 234, 0.12);
              border-color: rgba(102, 126, 234, 0.2);
            }

            .capability-icon-wrap {
              width: 32px;
              height: 32px;
              border-radius: 8px;
              display: flex;
              align-items: center;
              justify-content: center;
              flex-shrink: 0;
              box-shadow: 0 3px 10px rgba(0, 0, 0, 0.12);
            }

            .capability-info {
              flex: 1;
              min-width: 0;

              .capability-name {
                display: block;
                font-size: 13px;
                font-weight: 600;
                color: #333;
                margin-bottom: 3px;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
              }

              .capability-status {
                display: flex;
                align-items: center;
                gap: 5px;

                .status-dot {
                  width: 6px;
                  height: 6px;
                  border-radius: 50%;
                  background: #dcdfe6;

                  &.active {
                    background: #67c23a;
                    box-shadow: 0 0 6px rgba(103, 194, 58, 0.5);
                    animation: pulse-dot 1.8s infinite;
                  }
                }

                .status-text {
                  font-size: 11px;
                  color: #999;
                  font-weight: 500;
                }
              }
            }
          }
        }

        .capability-footer {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding-top: 14px;
          border-top: 1px solid #f0f0f0;

          .footer-stat {
            display: flex;
            align-items: baseline;
            gap: 6px;

            .stat-number {
              font-size: 24px;
              font-weight: 800;
              color: #667eea;
              line-height: 1;
            }

            .stat-label {
              font-size: 12px;
              color: #888;
              font-weight: 500;
            }
          }

          .footer-badge {
            display: flex;
            align-items: center;
            gap: 6px;
            padding: 6px 12px;
            background: linear-gradient(135deg, rgba(103, 194, 58, 0.08) 0%, rgba(103, 194, 58, 0.04) 100%);
            border: 1px solid rgba(103, 194, 58, 0.2);
            border-radius: 20px;
            font-size: 11px;
            color: #67c23a;
            font-weight: 600;

            .el-icon {
              font-weight: 700;
            }
          }
        }
      }
    }
  }
  
  // 波浪过渡效果
  .wave-transition {
    position: absolute;
    bottom: -1px;
    left: 0;
    right: 0;
    z-index: 2;
    
    svg {
      display: block;
      width: 100%;
      height: 80px;
    }
  }
}

/* ==================== Features Section - 带底部曲线过渡 ==================== */
.features-section {
  padding: 120px 5% 140px;
  background: white;
  position: relative;
  
  // 底部曲线过渡到工作原理区
  &::after {
    content: '';
    position: absolute;
    bottom: -1px;
    left: 0;
    right: 0;
    height: 140px;
    background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 140' preserveAspectRatio='none'%3E%3Cpath d='M0,80 C360,20 720,130 1080,60 C1260,30 1380,70 1440,50 L1440,140 L0,140 Z' fill='%23f8fafc'/%3E%3C/svg%3E") no-repeat bottom center;
    background-size: cover;
  }
  
  .features-container {
    max-width: 1200px;
    margin: 0 auto;
  }
  
  .section-header {
    text-align: center;
    margin-bottom: 68px;
    
    .section-tag {
      display: inline-block;
      padding: 8px 20px;
      background: rgba(102, 126, 234, 0.08);
      color: #667eea;
      border-radius: 25px;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.5px;
      margin-bottom: 18px;
    }
    
    .section-title {
      font-size: clamp(32px, 4vw, 48px);
      font-weight: 800;
      color: #1a1a1a;
      margin-bottom: 18px;
      letter-spacing: -1.2px;
    }
    
    .section-subtitle {
      font-size: clamp(16px, 1.4vw, 19px);
      color: #666;
      max-width: 650px;
      margin: 0 auto;
      line-height: 1.7;
    }
  }
  
  .features-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 32px;
    
    @media (max-width: 900px) {
      grid-template-columns: 1fr;
      max-width: 500px;
      margin: 0 auto;
    }
    
    .feature-card {
      padding: 40px 32px;
      background: linear-gradient(145deg, #ffffff 0%, #f8f9fc 100%);
      border-radius: 24px;
      border: 1px solid rgba(102, 126, 234, 0.06);
      transition: all 0.45s cubic-bezier(0.25, 0.46, 0.45, 0.94);
      animation: fade-in-up 0.7s ease backwards;
      
      &:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 25px 60px rgba(102, 126, 234, 0.12);
        border-color: rgba(102, 126, 234, 0.15);
      }
      
      .feature-icon {
        width: 72px;
        height: 72px;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 26px;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.12);
      }
      
      .feature-title {
        font-size: 22px;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 14px;
      }
      
      .feature-desc {
        font-size: 15px;
        color: #666;
        line-height: 1.75;
        margin-bottom: 22px;
      }
      
      .feature-tags {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        
        .tag {
          padding: 5px 14px;
          background: rgba(102, 126, 234, 0.06);
          border-radius: 8px;
          font-size: 12px;
          color: #667eea;
          font-weight: 500;
        }
      }
    }
  }
}

/* ==================== Process Section - 柔和渐变背景 ==================== */
.process-section {
  position: relative;
  padding: 100px 5% 120px;
  background: linear-gradient(180deg, #f8fafc 0%, #f2f6fa 40%, #eaf0f6 100%);
  overflow: hidden;
  
  // 顶部与功能区曲线衔接
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 100px;
    background: linear-gradient(to bottom, transparent, rgba(248, 250, 252, 0.5));
    pointer-events: none;
  }
  
  // 底部柔和渐变过渡到技术区（使用渐变层替代 SVG 曲线）
  &::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 200px;
    background: linear-gradient(to bottom, 
      rgba(234, 240, 246, 0) 0%, 
      rgba(19, 22, 47, 0.02) 30%, 
      rgba(19, 22, 47, 0.08) 60%, 
      rgba(19, 22, 47, 0.15) 80%, 
      rgba(19, 22, 47, 0.25) 100%);
    pointer-events: none;
  }
  
  .process-bg-shape {
    position: absolute;
    top: -200px;
    right: -200px;
    width: 600px;
    height: 600px;
    background: radial-gradient(circle, rgba(102, 126, 234, 0.08) 0%, transparent 70%);
    border-radius: 50%;
  }
  
  .process-container {
    max-width: 1000px;
    margin: 0 auto;
    position: relative;
  }
  
  .section-header.light {
    text-align: center;
    margin-bottom: 64px;
    
    .section-tag.outline {
      background: linear-gradient(135deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.06));
      border: 1px solid rgba(102, 126, 234, 0.15);
      color: #555;
      border-radius: 25px;
      padding: 7px 22px;
      font-size: 13px;
      font-weight: 600;
      display: inline-block;
      margin-bottom: 18px;
    }
    
    .section-title {
      font-size: clamp(30px, 4vw, 44px);
      font-weight: 800;
      color: #1a1a1a;
      margin-bottom: 16px;
      letter-spacing: -1px;
    }
    
    .section-subtitle {
      font-size: 17px;
      color: #666;
      line-height: 1.6;
    }
  }
  
  .process-timeline {
    display: flex;
    flex-direction: column;
    gap: 28px;
    
    .process-step {
      display: flex;
      align-items: flex-start;
      gap: 36px;
      position: relative;
      
      .step-number-wrapper {
        flex-shrink: 0;
        
        .step-number {
          width: 64px;
          height: 64px;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          border-radius: 18px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 24px;
          font-weight: 800;
          box-shadow: 0 12px 30px rgba(102, 126, 234, 0.3);
        }
      }
      
      .step-content {
        flex: 1;
        padding: 28px 32px;
        background: white;
        border-radius: 20px;
        box-shadow: 0 6px 25px rgba(0, 0, 0, 0.05);
        
        .step-icon-wrapper {
          width: 56px;
          height: 56px;
          background: rgba(102, 126, 234, 0.08);
          border-radius: 14px;
          display: flex;
          align-items: center;
          justify-content: center;
          margin-bottom: 18px;
        }
        
        .step-title {
          font-size: 21px;
          font-weight: 700;
          color: #1a1a1a;
          margin-bottom: 10px;
        }
        
        .step-desc {
          font-size: 15px;
          color: #666;
          line-height: 1.7;
        }
      }
      
      .step-connector {
        position: absolute;
        left: 31px;
        top: 82px;
        display: flex;
        justify-content: center;
      }
    }
  }
}

/* ==================== Tech Section - 全宽深色带水平渐变 ==================== */
.tech-section {
  padding: 110px 5% 130px;
  background: linear-gradient(90deg, #13162f 0%, #1a1a3e 50%, #162047 100%);
  position: relative;
  overflow: hidden;
  
  // 顶部柔和光晕过渡
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 180px;
    background: radial-gradient(ellipse at top, rgba(102, 126, 234, 0.12) 0%, transparent 70%);
    pointer-events: none;
  }
  
  // 背景装饰
  &::after {
    content: '';
    position: absolute;
    inset: 0;
    background-image: 
      radial-gradient(circle at 20% 30%, rgba(102, 126, 234, 0.1) 0%, transparent 50%),
      radial-gradient(circle at 80% 70%, rgba(240, 147, 251, 0.07) 0%, transparent 50%);
    pointer-events: none;
  }
  
  // 底部曲线过渡到统计区
  .tech-bottom-curve {
    position: absolute;
    bottom: -1px;
    left: 0;
    right: 0;
    height: 120px;
    background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 120' preserveAspectRatio='none'%3E%3Cpath d='M0,60 C300,110 500,10 800,70 C1050,115 1250,30 1440,65 L1440,120 L0,120 Z' fill='%23f5f7fa'/%3E%3C/svg%3E") no-repeat bottom center;
    background-size: cover;
  }
  
  .tech-container {
    max-width: 1400px;
    margin: 0 auto;
    position: relative;
  }
  
  .tech-layout {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 80px;
    align-items: center;
    
    @media (max-width: 968px) {
      grid-template-columns: 1fr;
    }
  }
  
  .tech-info {
    .section-tag.dark {
      display: inline-block;
      padding: 8px 20px;
      background: rgba(167, 139, 250, 0.12);
      color: #a78bfa;
      border-radius: 25px;
      font-size: 13px;
      font-weight: 600;
      margin-bottom: 24px;
    }
    
    .section-title {
      font-size: clamp(34px, 4vw, 48px);
      font-weight: 800;
      line-height: 1.15;
      margin-bottom: 28px;
      color: white;
      
      &.left-align {
        text-align: left;
      }
      
      .text-gradient {
        background: linear-gradient(135deg, #667eea 0%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
      }
    }
    
    .tech-desc {
      font-size: 17px;
      line-height: 1.85;
      color: #b0b8cc;
      margin-bottom: 32px;
    }
    
    .tech-list {
      margin-bottom: 36px;
      
      .tech-list-item {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 11px 0;
        font-size: 15px;
        color: #c8cde0;
      }
    }
    
    .tech-btn {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 16px 36px;
      font-size: 16px;
      font-weight: 600;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      border: none;
      border-radius: 14px;
      color: white;
      cursor: pointer;
      box-shadow: 0 12px 35px rgba(102, 126, 234, 0.35);
      transition: all 0.35s ease;
      
      &:hover {
        transform: translateY(-3px);
        box-shadow: 0 18px 45px rgba(102, 126, 234, 0.5);
      }
      
      span {
        transition: transform 0.3s;
      }
      
      &:hover span {
        transform: translateX(5px);
      }
    }
  }
  
  .tech-visual {
    .architecture-diagram {
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: 24px;
      padding: 36px;
      backdrop-filter: blur(10px);
      
      .arch-layer {
        margin-bottom: 24px;
        
        .layer-label {
          font-size: 11px;
          color: #777;
          text-transform: uppercase;
          letter-spacing: 1.5px;
          margin-bottom: 12px;
          display: block;
        }
        
        .layer-box {
          background: rgba(255, 255, 255, 0.04);
          border: 1px solid rgba(255, 255, 255, 0.08);
          border-radius: 14px;
          padding: 18px 22px;
          display: flex;
          align-items: center;
          gap: 12px;
          font-size: 14px;
          color: #c8cde0;
          
          &.result {
            justify-content: center;
            background: rgba(103, 194, 58, 0.08);
            border-color: rgba(103, 194, 58, 0.2);
            color: #67c23a;
          }
        }
        
        .layer-boxes {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 14px;
          
          .model-box {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 12px;
            padding: 20px 16px;
            text-align: center;
            
            &.vision {
              border-top: 3px solid #667eea;
            }
            
            &.text {
              border-top: 3px solid #f093fb;
            }
            
            span:first-child {
              display: block;
              font-size: 13px;
              font-weight: 600;
              color: #e0e4ee;
              margin-bottom: 5px;
            }
            
            .box-sub {
              font-size: 11px;
              color: #888;
            }
          }
        }
      }
      
      .arch-arrow {
        text-align: center;
        color: #444;
        margin: 10px 0;
      }
    }
  }
}

/* ==================== Stats Section - 全宽SVG曲线过渡 ==================== */
.stats-section {
  position: relative;
  padding: 100px 5% 120px;
  background: linear-gradient(180deg, #f5f7fa 0%, #eef2f6 50%, #e8ecf2 100%);
  
  // 顶部与深色技术区衔接光晕
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 100px;
    background: radial-gradient(ellipse at center, rgba(102, 126, 234, 0.08) 0%, transparent 70%);
    pointer-events: none;
  }
  
  // 底部SVG波浪曲线过渡到CTA紫色区域
  // 填充色使用CTA起始色#667eea确保一致
  &::after {
    content: '';
    position: absolute;
    bottom: -1px;
    left: 0;
    right: 0;
    height: 110px;
    background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 110' preserveAspectRatio='none'%3E%3Cpath d='M0,64 C240,20 480,100 720,52 C960,4 1200,92 1440,46 L1440,110 L0,110 Z' fill='%23667eea'/%3E%3C/svg%3E") no-repeat bottom center;
    background-size: cover;
    pointer-events: none;
  }
  
  // 右下角装饰圆球（与CTA区c1拼接成完整形状）
  .stats-circle-bridge {
    position: absolute;
    width: 400px;
    height: 400px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.06);
    bottom: -220px;
    right: -100px;
    pointer-events: none;
  }
  
  .stats-glow {
    position: absolute;
    border-radius: 50%;
    filter: blur(100px);
    
    &.glow-1 {
      width: 450px;
      height: 450px;
      background: rgba(102, 126, 234, 0.1);
      top: -120px;
      left: 8%;
    }
    
    &.glow-2 {
      width: 380px;
      height: 380px;
      background: rgba(240, 147, 251, 0.08);
      bottom: -60px;
      right: 12%;
    }
  }
  
  .stats-container {
    position: relative;
    max-width: 1300px;
    margin: 0 auto;
  }
  
  .stats-content-wrapper {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 60px;
    padding: 0 20px;
    
    @media (max-width: 1024px) {
      flex-direction: column;
      gap: 40px;
    }
  }

  .stats-text-content {
    flex: 1;
    max-width: 520px;
    
    .stats-main-title {
      font-size: clamp(36px, 4vw, 52px);
      font-weight: 800;
      color: #1a1a1a;
      margin-bottom: 24px;
      line-height: 1.15;
      letter-spacing: -1px;
    }
    
    .stats-main-desc {
      font-size: 20px;
      font-weight: 500;
      color: #333;
      margin-bottom: 16px;
      line-height: 1.6;
    }
    
    .stats-sub-desc {
      font-size: 15px;
      color: #666;
      line-height: 1.7;
      margin-bottom: 32px;
    }
    
    .stats-features-list {
      display: flex;
      flex-direction: column;
      gap: 14px;
      
      .feature-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 18px;
        background: rgba(102, 126, 234, 0.04);
        border-radius: 12px;
        transition: all 0.3s ease;
        
        &:hover {
          background: rgba(102, 126, 234, 0.08);
          transform: translateX(5px);
        }
        
        .feature-icon {
          font-size: 20px;
        }
        
        .feature-text {
          font-size: 15px;
          font-weight: 600;
          color: #444;
        }
      }
    }
  }
  
  .stats-cardswap-wrapper {
    flex: 0 0 420px;
    height: 420px;
    position: relative;
    
    :deep(.card-swap-container) {
      position: relative;
      perspective: 900px;
      overflow: visible;
      width: 420px;
      height: 420px;
      
      .card {
        position: absolute;
        top: 50%;
        left: 50%;
        width: 420px;
        height: 420px;
        border-radius: 24px;
        background: white;
        padding: 32px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.06);
        border: 1px solid rgba(102, 126, 234, 0.05);
        transform-style: preserve-3d;
        will-change: transform;
        backface-visibility: hidden;
        -webkit-backface-visibility: hidden;
        cursor: pointer;
        transition: box-shadow 0.3s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        
        &:hover {
          box-shadow: 0 20px 60px rgba(102, 126, 234, 0.15);
        }
        
        .card-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 32px;
          
          .stat-icon-wrap {
            width: 64px;
            height: 64px;
            border-radius: 18px;
            display: flex;
            align-items: center;
            justify-content: center;
          }
          
          .card-tag {
            font-size: 13px;
            font-weight: 600;
            padding: 8px 16px;
            border-radius: 30px;
            background: rgba(0, 0, 0, 0.04);
            color: #666;
            letter-spacing: 0.5px;
            
            &.accuracy { color: #409eff; background: rgba(64, 158, 255, 0.08); }
            &.speed { color: #67c23a; background: rgba(103, 194, 58, 0.08); }
            &.reliable { color: #e6a23c; background: rgba(230, 162, 60, 0.08); }
          }
        }
        
        .card-body {
          text-align: center;
          margin-top: 32px;
          padding-bottom: 24px;
          padding-top: 16px;
          
          .stat-number {
            font-size: 56px;
            font-weight: 800;
            color: #1a1a1a;
            margin-bottom: 14px;
            letter-spacing: -2px;
            line-height: 1;
          }
          
          .stat-label-large {
            font-size: 20px;
            font-weight: 600;
            color: #333;
            margin-bottom: 14px;
          }
          
          .stat-desc {
            font-size: 14px;
            color: #888;
            line-height: 1.5;
          }
        }
      }
    }
  }
}

/* ==================== CTA Section - 紫色渐变与SVG曲线无缝衔接 ==================== */
.cta-section {
  position: relative;
  padding: 80px 5% 110px;
  // 起始色必须与stats区SVG曲线填充色#667eea完全一致
  background: linear-gradient(180deg, #667eea 0%, #6b6fe8 20%, #764ba2 55%, #9333ea 100%);
  overflow: hidden;
  
  // 顶部微光晕柔化（不使用强渐变，避免与曲线冲突）
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 120px;
    background: radial-gradient(ellipse at center, rgba(255, 255, 255, 0.08) 0%, transparent 70%);
    pointer-events: none;
  }
  
  .cta-bg-effects {
    position: absolute;
    inset: 0;
    
    .cta-circle {
      position: absolute;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.06);
      
      &.c1 {
        width: 320px;
        height: 320px;
        top: 20%;
        right: -80px;
      }
      
      &.c2 {
        width: 250px;
        height: 250px;
        bottom: -80px;
        left: 10%;
      }
      
      &.c3 {
        width: 180px;
        height: 180px;
        top: 40%;
        left: 5%;
      }
    }
  }
  
  .cta-container {
    position: relative;
    max-width: 900px;
    margin: 0 auto;
    text-align: center;
  }
  
  .cta-content {
    .cta-title {
      font-size: clamp(34px, 5vw, 48px);
      font-weight: 800;
      color: white;
      margin-bottom: 20px;
      line-height: 1.2;
    }
    
    .cta-desc {
      font-size: 19px;
      color: rgba(255, 255, 255, 0.88);
      margin-bottom: 40px;
      line-height: 1.65;
    }
    
    .cta-buttons {
      display: flex;
      justify-content: center;
      gap: 18px;
      margin-bottom: 24px;
      flex-wrap: wrap;
      
      .cta-btn-primary {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        padding: 18px 40px;
        font-size: 17px;
        font-weight: 600;
        background: white;
        color: #667eea;
        border: none;
        border-radius: 14px;
        cursor: pointer;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.2);
        transition: all 0.35s ease;
        
        &:hover {
          transform: translateY(-3px) scale(1.02);
          box-shadow: 0 18px 50px rgba(0, 0, 0, 0.28);
        }
        
        .btn-icon {
          transition: transform 0.3s;
        }
        
        &:hover .btn-icon {
          transform: translateX(5px);
        }
      }
      
      .cta-btn-outline {
        padding: 18px 38px;
        font-size: 17px;
        font-weight: 500;
        background: transparent;
        color: white;
        border: 2px solid rgba(255, 255, 255, 0.35);
        border-radius: 14px;
        cursor: pointer;
        transition: all 0.35s ease;
        
        &:hover {
          border-color: white;
          background: rgba(255, 255, 255, 0.12);
        }
      }
    }
    
    .cta-note {
      font-size: 14px;
      color: rgba(255, 255, 255, 0.6);
    }
  }
}

/* ==================== Gradual Blur Bottom ==================== */
.gradual-blur-bottom {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 8rem;
  pointer-events: none;
  z-index: 100;
  isolation: isolate;
  
  .blur-layer {
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 1;
  }
}

/* ==================== Animations ==================== */
@keyframes pulse-dot {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(1.25); }
}

@keyframes pulse-dot-success {
  0%, 100% { opacity: 1; transform: scale(1); box-shadow: 0 0 10px rgba(103, 194, 58, 0.5); }
  50% { opacity: 0.6; transform: scale(1.25); box-shadow: 0 0 18px rgba(103, 194, 58, 0.7); }
}

@keyframes float-up {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-18px); }
}

@keyframes float-slow {
  0%, 100% { transform: translate(0, 0); }
  33% { transform: translate(30px, -20px); }
  66% { transform: translate(-20px, 15px); }
}

@keyframes bounce-down {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(5px); }
}

@keyframes fill-progress {
  from { width: 0%; }
  to { width: 94.7%; }
}

@keyframes fade-in-up {
  from {
    opacity: 0;
    transform: translateY(35px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 响应式调整 */
@media (max-width: 1024px) {
  .hero-section {
    padding: 120px 5% 80px;
    
    .hero-container {
      flex-direction: column;
      text-align: center;
    }
    
    .hero-content {
      .hero-actions {
        justify-content: center;
      }
      
      .hero-stats {
        justify-content: center;
        flex-wrap: wrap;
      }
      
      .hero-description {
        margin-left: auto;
        margin-right: auto;
      }
    }
    
    .hero-visual {
      margin-top: 50px;
      
      .visual-card {
        width: 240px;
      }
    }
  }
  
  .features-section,
  .process-section,
  .tech-section,
  .stats-section,
  .cta-section {
    padding: 80px 5%;
  }
}

@media (max-width: 640px) {
  .hero-stats {
    flex-direction: column !important;
    gap: 16px !important;
    
    .stat-divider {
      width: 60px !important;
      height: 1px !important;
    }
  }
  
  .process-step {
    flex-direction: column;
    
    .step-connector {
      display: none;
    }
  }
  
  .hero-visual {
    flex-direction: column;
    align-items: center;
  }
}
</style>
