/**
 * 应用入口文件
 * 初始化Vue应用，配置全局插件和样式
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'

// 导入Element Plus样式
import 'element-plus/dist/index.css'
// 导入全局样式
import './styles/global.scss'

/**
 * 创建Vue应用实例
 */
const app = createApp(App)

/**
 * 注册所有Element Plus图标
 */
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

/**
 * 使用插件
 */
app.use(createPinia())    // 状态管理
app.use(router)           // 路由
app.use(ElementPlus)      // UI组件库

/**
 * 挂载应用
 */
app.mount('#app')
