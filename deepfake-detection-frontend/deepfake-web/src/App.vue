<template>
  <!-- 应用根组件 -->
  <router-view v-slot="{ Component }">
    <transition name="fade" mode="out-in">
      <component :is="Component" />
    </transition>
  </router-view>
</template>

<script setup lang="ts">
/**
 * 应用根组件
 * 提供全局路由过渡动画
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */
</script>

<style scoped>
/**
 * 路由切换过渡动画
 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
