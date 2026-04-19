/**
 * 路由配置
 * 配置Vue Router路由表和导航守卫
 * 
 * @author Deepfake Detection Team
 * @version 2.0.0
 */

import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

/**
 * 路由配置表
 */
const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Layout',
    component: () => import('@views/Layout.vue'),
    redirect: '/home',
    children: [
      {
        path: '/home',
        name: 'Home',
        component: () => import('@views/HomeView.vue'),
        meta: {
          title: '首页',
          icon: 'HomeFilled'
        }
      },
      {
        path: '/detect',
        name: 'Detect',
        component: () => import('@views/DetectView.vue'),
        meta: {
          title: '伪脸检测',
          icon: 'Search'
        }
      },
      {
        path: '/history',
        name: 'History',
        component: () => import('@views/HistoryView.vue'),
        meta: {
          title: '检测历史',
          icon: 'Clock'
        }
      },
      {
        path: '/about',
        name: 'About',
        component: () => import('@views/AboutView.vue'),
        meta: {
          title: '关于系统',
          icon: 'InfoFilled'
        }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@views/NotFoundView.vue')
  }
]

/**
 * 创建路由实例
 */
const router = createRouter({
  history: createWebHistory(),
  routes,
  // 滚动行为配置
  scrollBehavior() {
    return { top: 0 }
  }
})

/**
 * 全局前置守卫
 * 可用于权限验证、页面标题设置等
 */
router.beforeEach((to, from, next) => {
  // 设置页面标题
  const title = to.meta.title as string
  if (title) {
    document.title = `${title} - Deepfake Detection`
  } else {
    document.title = 'Deepfake Detection - 基于CLIP的伪脸检测系统'
  }
  
  next()
})

export default router
