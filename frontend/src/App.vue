<template>
  <div class="app-container">
    <div class="global-bg">
      <div class="shape shape-1"></div>
      <div class="shape shape-2"></div>
      <div class="shape shape-3"></div>
    </div>

    <div class="content-layer">
      <NavBar v-if="!$route.meta.hideNavbar" />

      <router-view v-slot="{ Component }">
        <transition name="fade-slide" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </div>
  </div>
</template>

<script setup>
import NavBar from './components/NavBar.vue'
</script>

<style>
/* 确保占满屏幕 */
.app-container {
  min-height: 100vh;
  position: relative;
  overflow-x: hidden; /* 防止光斑溢出产生滚动条 */
}

/* --- 背景层样式 --- */
.global-bg {
  position: fixed;
  top: 0; left: 0; width: 100%; height: 100%;
  z-index: 0;
  background-color: #f0f2f5;
  transition: background-color 0.5s;
}

/* 暗黑模式背景 */
html.dark .global-bg {
  background-color: #0f172a; /* 夜间深蓝黑 */
}

/* 动态光斑 (日夜通用，但透明度不同) */
.shape {
  position: absolute;
  filter: blur(80px);
  border-radius: 50%;
  opacity: 0.6;
  animation: float 20s infinite alternate;
}

html.dark .shape {
  opacity: 0.4;
  filter: blur(100px);
}

.shape-1 {
  width: 500px; height: 500px;
  background: #409EFF;
  top: -100px; left: -100px;
}

.shape-2 {
  width: 400px; height: 400px;
  background: #7c3aed;
  bottom: -50px; right: -50px;
  animation-delay: -5s;
}

.shape-3 {
  width: 300px; height: 300px;
  background: #06b6d4;
  top: 40%; left: 40%;
  opacity: 0.3;
  animation-duration: 25s;
}

@keyframes float {
  0% { transform: translate(0, 0) rotate(0deg); }
  100% { transform: translate(50px, 50px) rotate(20deg); }
}

.content-layer {
  position: relative;
  z-index: 1;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
</style>
