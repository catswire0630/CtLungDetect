<template>
  <div class="login-wrapper">
    <div class="glass-card">
      <div class="left-panel">
        <div class="brand-content">
          <el-icon :size="60" class="brand-icon"><Monitor /></el-icon>
          <h1>AI MedVision</h1>
          <p>CT肿瘤智能诊断系统</p>
          <p class="sub-p">Deep Learning × Medical Imaging</p>
        </div>
      </div>

      <div class="right-panel">
        <h2 class="form-title">{{ isRegister ? 'Join Us' : 'Welcome Back' }}</h2>
        <p class="form-subtitle">{{ isRegister ? '创建您的医疗科研账号' : '登录以访问诊断工作台' }}</p>

        <el-form :model="form" class="custom-form">
          <el-form-item>
            <el-input
              v-model="form.username"
              placeholder="Username"
              :prefix-icon="User"
              size="large"
              class="glass-input"
            />
          </el-form-item>
          <el-form-item>
            <el-input
              v-model="form.password"
              type="password"
              placeholder="Password"
              :prefix-icon="Lock"
              show-password
              size="large"
              class="glass-input"
            />
          </el-form-item>

          <el-button type="primary" class="submit-btn" size="large" @click="handleSubmit" :loading="loading" round>
            {{ isRegister ? '注册 (Register)' : '登录 (Login)' }}
          </el-button>
        </el-form>

        <div class="footer-links">
          <span @click="isRegister = !isRegister">
            {{ isRegister ? '已有账号？去登录' : '没有账号？去注册' }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
/* ... Script 部分保持不变，逻辑是通用的 ... */
import { ref, reactive } from 'vue'
import { User, Lock, Monitor } from '@element-plus/icons-vue'
import axios from 'axios'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()
const isRegister = ref(false)
const loading = ref(false)
const form = reactive({ username: '', password: '' })

const handleSubmit = async () => {
  if (!form.username || !form.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  loading.value = true
  const url = isRegister.value ? 'http://127.0.0.1:5000/register' : 'http://127.0.0.1:5000/login'
  try {
    const res = await axios.post(url, form)
    if (res.data.success) {
      if (isRegister.value) {
        ElMessage.success('注册成功！请登录')
        isRegister.value = false
      } else {
        ElMessage.success('登录成功')
        localStorage.setItem('user_id', res.data.user_id)
        localStorage.setItem('username', res.data.username)
        router.push('/')
      }
    }
  } catch (err) {
    ElMessage.error(err.response?.data?.message || '操作失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 容器：让 App.vue 的背景透过来 */
.login-wrapper {
  height: 100vh;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* --- 核心：智能玻璃卡片 --- */
.glass-card {
  width: 900px;
  height: 550px;
  border-radius: 20px;
  display: flex;
  overflow: hidden;
  z-index: 1;
  transition: all 0.3s ease;

  /* [日间模式默认样式] */
  background: rgba(255, 255, 255, 0.65); /* 亮白玻璃 */
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.8);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.05);
}

/* [夜间模式适配] */
html.dark .glass-card {
  background: rgba(30, 41, 59, 0.7); /* 深黑玻璃 */
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}

/* --- 左侧面板 (品牌区) --- */
.left-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 40px;
  text-align: center;
  transition: all 0.3s;

  /* [日间] 淡淡的蓝色遮罩，增加层次感 */
  background: rgba(64, 158, 255, 0.1);
  color: #1e293b; /* 深色文字 */
}

/* [夜间] 深色遮罩 */
html.dark .left-panel {
  background: rgba(0, 0, 0, 0.3);
  color: #ffffff; /* 白色文字 */
}

.brand-icon {
  margin-bottom: 20px;
  color: #409EFF;
  /* 给图标加个发光效果 */
  filter: drop-shadow(0 0 10px rgba(64, 158, 255, 0.4));
}

.left-panel h1 {
  font-size: 2.5rem;
  margin: 0;
  font-weight: 800;
  letter-spacing: -1px;
}

.sub-p {
  margin-top: 10px;
  font-size: 0.9rem;
  opacity: 0.8; /* 稍微透明一点 */
  font-weight: 500;
}

/* --- 右侧面板 (表单区) --- */
.right-panel {
  flex: 1;
  padding: 50px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  /* [日间] 纯透明，直接显示卡片背景 */
  background: transparent;
}

/* 标题颜色适配 */
.form-title {
  margin: 0 0 10px 0;
  font-size: 2rem;
  color: #1e293b; /* [日间] 深灰 */
}
html.dark .form-title {
  color: #ffffff; /* [夜间] 亮白 */
}

.form-subtitle {
  margin-bottom: 30px;
  color: #64748b; /* [日间] 浅灰 */
}
html.dark .form-subtitle {
  color: #94a3b8; /* [夜间] 银灰 */
}

/* --- 输入框深度定制 --- */
/* 这里的 :deep 是为了穿透 Element Plus 的内部样式 */
.custom-form :deep(.el-input__wrapper) {
  box-shadow: none;
  border: 1px solid rgba(0, 0, 0, 0.1); /* [日间] 浅黑边框 */
  background-color: rgba(255, 255, 255, 0.5); /* [日间] 半透明白底 */
  transition: all 0.3s;
}

/* 输入框内的文字颜色 */
.custom-form :deep(.el-input__inner) {
  color: #333; /* [日间] 黑字 */
  height: 40px;
}

/* 输入框 - 夜间模式适配 */
html.dark .custom-form :deep(.el-input__wrapper) {
  border: 1px solid rgba(255, 255, 255, 0.1);
  background-color: rgba(0, 0, 0, 0.2); /* [夜间] 半透明黑底 */
}
html.dark .custom-form :deep(.el-input__inner) {
  color: #fff; /* [夜间] 白字 */
}

/* 聚焦时的效果 */
.custom-form :deep(.el-input__wrapper.is-focus) {
  border-color: #409EFF;
  background-color: rgba(255, 255, 255, 0.9);
}
html.dark .custom-form :deep(.el-input__wrapper.is-focus) {
  background-color: rgba(0, 0, 0, 0.4);
}

/* --- 按钮与链接 --- */
.submit-btn {
  width: 100%;
  margin-top: 20px;
  height: 45px;
  font-size: 16px;
  background: linear-gradient(90deg, #409EFF, #7c3aed);
  border: none;
  font-weight: bold;
  box-shadow: 0 4px 15px rgba(64, 158, 255, 0.3);
}
.submit-btn:hover {
  opacity: 0.9;
  transform: translateY(-2px);
}

.footer-links {
  margin-top: 20px;
  text-align: center;
  color: #409EFF;
  cursor: pointer;
  font-size: 0.9rem;
}
.footer-links:hover { text-decoration: underline; }
</style>
