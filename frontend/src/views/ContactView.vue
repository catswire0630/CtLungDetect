<template>
  <div class="contact-container">
    <div class="content-wrapper">
      <el-card class="contact-card glass-effect">
        <div class="profile-section">
          <el-avatar :size="100" src="https://github.com/catswire0630.png" class="avatar-hover" />
          <h2 class="author-name">catswire3</h2>
          <p class="author-bio">全栈开发 / 深度学习研究</p>
          <div class="tags">
            <el-tag effect="plain" round>Vue 3</el-tag>
            <el-tag effect="plain" round type="success">Flask</el-tag>
            <el-tag effect="plain" round type="warning">PyTorch</el-tag>
          </div>
        </div>

        <el-divider>
          <el-icon><Star /></el-icon> 联系方式
        </el-divider>

        <div class="info-list">
          <div class="info-item" @click="openGithub">
            <div class="icon-box bg-black">
              <img src="https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png" style="width: 24px; filter: invert(1);">
            </div>
            <div class="info-content">
              <div class="label">GitHub</div>
              <div class="value link">github.com/catswire0630</div>
            </div>
            <el-icon class="arrow"><ArrowRight /></el-icon>
          </div>

          <div class="info-item" @click="copyEmail">
            <div class="icon-box bg-blue">
              <el-icon :size="20" color="white"><Message /></el-icon>
            </div>
            <div class="info-content">
              <div class="label">Email</div>
              <div class="value">1392725391@qq.com</div>
            </div>
            <el-icon class="arrow"><CopyDocument /></el-icon>
          </div>
        </div>

        <div class="feedback-note">
          <p>如果您在使用过程中遇到任何 Bug 或有功能建议，<br>欢迎通过邮件或 GitHub Issues 反馈。</p>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { Star, Message, ArrowRight, CopyDocument } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// 跳转 GitHub
const openGithub = () => {
  window.open('https://github.com/catswire0630', '_blank')
}

// 复制邮箱
const copyEmail = async () => {
  try {
    await navigator.clipboard.writeText('1392725391@qq.com')
    ElMessage.success('邮箱已复制到剪贴板')
  } catch (err) {
    ElMessage.error('复制失败，请手动复制')
  }
}
</script>

<style scoped>
.contact-container {
  padding: 40px 20px;
  background-color: transparent; /* 透出全局背景 */
  min-height: calc(100vh - 60px);
  display: flex;
  justify-content: center;
  align-items: center; /* 垂直居中 */
}

.contact-card {
  width: 500px;
  border-radius: 16px;
  padding: 20px;
  /* 毛玻璃效果已在 global.css 定义，这里微调 */
  backdrop-filter: blur(20px);
}

.profile-section {
  text-align: center;
  margin-bottom: 30px;
}

.avatar-hover {
  border: 4px solid rgba(255, 255, 255, 0.3);
  transition: transform 0.3s;
}
.avatar-hover:hover {
  transform: rotate(360deg);
}

.author-name {
  margin: 15px 0 5px;
  font-size: 24px;
  color: var(--el-text-color-primary);
}

.author-bio {
  color: var(--el-text-color-secondary);
  font-size: 14px;
  margin-bottom: 15px;
}

.tags {
  display: flex;
  justify-content: center;
  gap: 10px;
}

.info-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.info-item {
  display: flex;
  align-items: center;
  padding: 15px;
  border-radius: 12px;
  background: rgba(128, 128, 128, 0.05);
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid transparent;
}

.info-item:hover {
  background: rgba(128, 128, 128, 0.1);
  transform: translateX(5px);
  border-color: var(--el-color-primary);
}

.icon-box {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
}

.bg-black { background: #24292e; }
.bg-blue { background: linear-gradient(135deg, #409EFF, #3b82f6); }

.info-content {
  flex: 1;
}

.label {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

.value {
  font-size: 16px;
  font-weight: 500;
  color: var(--el-text-color-primary);
}

.link {
  color: #409EFF;
}

.arrow {
  color: var(--el-text-color-placeholder);
}

.feedback-note {
  margin-top: 30px;
  text-align: center;
  font-size: 12px;
  color: var(--el-text-color-secondary);
  line-height: 1.5;
}
</style>
