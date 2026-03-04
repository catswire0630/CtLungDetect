<template>
  <div class="about-container">
    <div class="content-wrapper">
      <div class="header-section">
        <h1>🛠️ 系统技术实现原理</h1>
        <p class="subtitle">System Architecture & Core Algorithms</p>
      </div>

      <el-card class="section-card glass-effect" shadow="hover">
        <template #header>
          <div class="card-header">
            <el-icon :size="20" style="margin-right: 8px"><Operation /></el-icon>
            <span>智能诊断处理流水线</span>
          </div>
        </template>
        <el-steps :active="4" align-center finish-status="success" class="custom-steps">
          <el-step title="数据预处理" description="DICOM 解析 / 归一化 / 窗宽窗位调整" />
          <el-step title="病灶分割" description="Attention U-Net / ROI 区域提取" />
          <el-step title="特征融合" description="ResNet50 深度特征 + 影像组学特征" />
          <el-step title="诊断决策" description="SVM 分类器 / 恶性概率计算" />
        </el-steps>
      </el-card>

      <el-row :gutter="20" style="margin-top: 20px;">
        <el-col :span="14">
          <el-card class="section-card h-full glass-effect" shadow="hover">
            <template #header>
              <div class="card-header">
                <el-icon :size="20" style="margin-right: 8px"><TrendCharts /></el-icon>
                <span>模型训练策略 (Training Strategy)</span>
              </div>
            </template>
            <el-timeline style="padding-left: 10px;">
              <el-timeline-item type="primary" :hollow="true" timestamp="Step 1: 数据增强 (Data Augmentation)">
                <div class="timeline-content">
                  针对 LIDC-IDRI 数据集样本不平衡问题，采用<strong>随机旋转、水平翻转、Mosaic 拼接</strong>等技术扩充正样本，提升模型泛化能力。
                </div>
              </el-timeline-item>
              <el-timeline-item type="warning" :hollow="true" timestamp="Step 2: 迁移学习 (Transfer Learning)">
                <div class="timeline-content">
                  加载 <strong>ImageNet</strong> 预训练权重初始化 ResNet 主干网络，冻结前 3 层参数，仅训练高层语义特征，加快收敛速度。
                </div>
              </el-timeline-item>
              <el-timeline-item type="success" :hollow="true" timestamp="Step 3: 联合优化 (Optimization)">
                <div class="timeline-content">
                  使用 <strong>AdamW 优化器</strong> 配合 Cosine Annealing学习率衰减策略，避免陷入局部最优解，最终在验证集达到 98.5% 精度。
                </div>
              </el-timeline-item>
            </el-timeline>
          </el-card>
        </el-col>

        <el-col :span="10">
          <el-card class="section-card h-full glass-effect" shadow="hover">
            <template #header>
              <div class="card-header">
                <el-icon :size="20" style="margin-right: 8px"><Trophy /></el-icon>
                <span>核心优势 (Advantages)</span>
              </div>
            </template>

            <div class="advantage-grid">
              <div class="adv-item">
                <div class="adv-icon bg-blue"><el-icon><Aim /></el-icon></div>
                <div class="adv-text">
                  <div class="adv-title">高精准度</div>
                  <div class="adv-desc">平均 Dice 系数 > 0.85</div>
                </div>
              </div>
              <div class="adv-item">
                <div class="adv-icon bg-purple"><el-icon><Timer /></el-icon></div>
                <div class="adv-text">
                  <div class="adv-title">极速推理</div>
                  <div class="adv-desc">单例诊断耗时 < 2.0s</div>
                </div>
              </div>
              <div class="adv-item">
                <div class="adv-icon bg-green"><el-icon><Reading /></el-icon></div>
                <div class="adv-text">
                  <div class="adv-title">可解释性</div>
                  <div class="adv-desc">提供 Grad-CAM 热力图</div>
                </div>
              </div>
              <div class="adv-item">
                <div class="adv-icon bg-orange"><el-icon><Coin /></el-icon></div>
                <div class="adv-text">
                  <div class="adv-title">轻量化部署</div>
                  <div class="adv-desc">支持消费级显卡运行</div>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="20" style="margin-top: 20px;">
        <el-col :span="12">
          <el-card class="section-card h-full glass-effect" shadow="hover">
            <template #header>
              <div class="card-header">
                <el-icon :size="20" style="margin-right: 8px"><Cpu /></el-icon>
                <span>核心算法架构详情</span>
              </div>
            </template>
            <el-collapse v-model="activeNames" class="custom-collapse">
              <el-collapse-item title="1. 肺结节分割网络 (Segmentation)" name="1">
                <div class="text-content">
                  采用改进的 <strong>Attention U-Net</strong> 架构。通过引入注意力机制（Attention Gates），抑制背景噪声，使模型更专注于肺结节区域，从而提高微小病灶的分割精度。
                </div>
              </el-collapse-item>
              <el-collapse-item title="2. 良恶性分类网络 (Classification)" name="2">
                <div class="text-content">
                  基于 <strong>ResNet-50</strong> 残差网络提取高维图像特征，并结合 PyRadiomics 提取的纹理特征。最终通过全连接层或 SVM 输出恶性概率评分。
                </div>
              </el-collapse-item>
              <el-collapse-item title="3. 损失函数优化 (Loss Function)" name="3">
                <div class="text-content">
                  使用 <strong>Dice Loss</strong> 与 <strong>Cross Entropy Loss</strong> 的加权组合，解决医学影像中正负样本（结节与背景）极度不平衡的问题。
                </div>
              </el-collapse-item>
            </el-collapse>
          </el-card>
        </el-col>

        <el-col :span="12">
          <el-card class="section-card h-full glass-effect" shadow="hover">
            <template #header>
              <div class="card-header">
                <el-icon :size="20" style="margin-right: 8px"><Platform /></el-icon>
                <span>全栈技术架构</span>
              </div>
            </template>
            <el-descriptions :column="1" border class="tech-desc">
              <el-descriptions-item label="前端框架">Vue 3 + Vite + Element Plus</el-descriptions-item>
              <el-descriptions-item label="后端服务">Python Flask (RESTful API)</el-descriptions-item>
              <el-descriptions-item label="深度学习">PyTorch / TensorFlow</el-descriptions-item>
              <el-descriptions-item label="图像处理">OpenCV / SimpleITK / NumPy</el-descriptions-item>
              <el-descriptions-item label="数据存储">MySQL 8.0 (持久化病历)</el-descriptions-item>
            </el-descriptions>

            <div class="architecture-diagram">
              <el-tag type="info">B/S 架构</el-tag>
              <el-tag type="success" style="margin-left: 10px">前后端分离</el-tag>
              <el-tag type="warning" style="margin-left: 10px">Docker 容器化</el-tag>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import {
  Operation, Cpu, Platform, TrendCharts, Trophy,
  Aim, Timer, Reading, Coin
} from '@element-plus/icons-vue'

const activeNames = ref(['1', '2'])
</script>

<style scoped>
.about-container {
  padding: 40px 20px;
  background-color: transparent;
  min-height: calc(100vh - 60px);
  display: flex;
  justify-content: center;
}

.content-wrapper {
  width: 1100px;
}

.header-section {
  text-align: center;
  margin-bottom: 40px;
}

.header-section h1 {
  font-size: 2.5rem;
  margin-bottom: 10px;
  color: var(--el-text-color-primary);
  font-weight: 800;
  letter-spacing: -1px;
}

.subtitle {
  font-size: 1.2rem;
  color: var(--el-text-color-secondary);
  font-weight: 300;
}

.section-card {
  margin-bottom: 20px;
  border-radius: 12px;
}

.card-header {
  font-weight: bold;
  font-size: 18px;
  display: flex;
  align-items: center;
  color: var(--el-text-color-primary);
}

.text-content, .timeline-content {
  line-height: 1.6;
  font-size: 14px;
  color: var(--el-text-color-regular);
}

.timeline-content strong {
  color: #409EFF;
}

.h-full {
  height: 100%;
}

.architecture-diagram {
  margin-top: 20px;
  text-align: center;
  padding: 20px;
  border-radius: 8px;
  background: rgba(128, 128, 128, 0.1);
  border: 1px dashed var(--el-border-color);
}

/* --- 优势矩阵样式 --- */
.advantage-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  padding: 10px 0;
}

.adv-item {
  display: flex;
  align-items: center;
  padding: 15px;
  border-radius: 8px;
  background: rgba(128, 128, 128, 0.05); /* 轻微背景 */
  transition: transform 0.3s;
  border: 1px solid transparent;
}

.adv-item:hover {
  transform: translateY(-3px);
  background: rgba(128, 128, 128, 0.1);
  border-color: var(--el-color-primary-light-7);
}

.adv-icon {
  width: 45px;
  height: 45px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  margin-right: 15px;
  color: white;
  flex-shrink: 0;
}

.bg-blue { background: linear-gradient(135deg, #409EFF, #3b82f6); }
.bg-purple { background: linear-gradient(135deg, #8b5cf6, #d946ef); }
.bg-green { background: linear-gradient(135deg, #10b981, #34d399); }
.bg-orange { background: linear-gradient(135deg, #f59e0b, #fbbf24); }

.adv-text {
  overflow: hidden;
}

.adv-title {
  font-weight: bold;
  font-size: 15px;
  color: var(--el-text-color-primary);
  margin-bottom: 4px;
}

.adv-desc {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

/* 覆盖 Steps 文字颜色 */
:deep(.el-step__title) {
  color: var(--el-text-color-primary) !important;
}
:deep(.el-step__description) {
  color: var(--el-text-color-secondary) !important;
}
</style>
