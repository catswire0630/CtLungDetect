<template>
  <el-menu
    :default-active="activeIndex"
    class="custom-nav"
    mode="horizontal"
    :ellipsis="false"
    router
  >
    <el-menu-item index="/" class="logo-item">
      <el-icon :size="28" class="logo-icon"><Monitor /></el-icon>
      <span class="brand-text">AI MedVision</span>
    </el-menu-item>

    <div class="flex-grow" />

    <el-menu-item index="/">首页诊断</el-menu-item>
    <el-menu-item index="/history">历史记录</el-menu-item>
    <el-menu-item index="/about">系统原理</el-menu-item>
    <el-menu-item index="/contact">关于</el-menu-item>

    <div class="flex-grow" />

    <div class="right-actions">
      <el-switch
        v-model="isDark"
        inline-prompt
        :active-icon="Moon"
        :inactive-icon="Sunny"
        style="margin-right: 20px; --el-switch-on-color: #4C4D4F; --el-switch-off-color: #f2f2f2; --el-switch-border-color: #dcdfe6;"
        @change="toggleDark"
      />

      <el-sub-menu index="user">
        <template #title>
          <el-avatar :size="32" src="https://cube.elemecdn.com/0/88/03b0d39583f48206768a7534e55bcpng.png" />
          <span style="margin-left: 8px">{{ username }}</span>
        </template>
        <el-menu-item @click="logout">退出登录</el-menu-item>
      </el-sub-menu>
    </div>
  </el-menu>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Monitor, Moon, Sunny } from '@element-plus/icons-vue'
import { useDark, useToggle } from '@vueuse/core' // 🔥 使用 VueUse

const router = useRouter()
const route = useRoute()
const username = ref('用户')
const activeIndex = ref('/')

// 🔥 初始化暗黑模式逻辑
const isDark = useDark()
const toggleDark = useToggle(isDark)

onMounted(() => {
  username.value = localStorage.getItem('username') || '用户'
  activeIndex.value = route.path
})

const logout = () => {
  localStorage.clear()
  router.push('/login')
}
</script>

<style scoped>
.custom-nav {
  padding: 0 20px;
  /* 毛玻璃效果 */
  backdrop-filter: blur(10px);
  background-color: rgba(255, 255, 255, 0.8) !important;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05) !important;
  position: sticky;
  top: 0;
  z-index: 100;
}

/* 暗黑模式下的导航栏 */
html.dark .custom-nav {
  background-color: rgba(0, 0, 0, 0.6) !important;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1) !important;
}

.flex-grow {
  flex-grow: 1;
}

.logo-icon {
  margin-right: 10px;
  color: #409EFF;
}

.brand-text {
  font-weight: 900;
  font-size: 20px;
  background: linear-gradient(45deg, #409EFF, #a55eea);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: -0.5px;
}

.right-actions {
  display: flex;
  align-items: center;
  height: 100%;
}
</style>
