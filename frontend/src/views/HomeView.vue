<template>
  <div class="home-container">
    <div class="main-content">
      <el-card class="diagnostic-card">
        <template #header>
          <div class="card-header">
            <div class="header-left">
              <span>🩺  CT肿瘤AI辅助诊断系统</span>
              <el-tag v-if="filesList.length > 1" type="warning" effect="dark" round size="small" style="margin-left: 10px; vertical-align: middle;">
                批量处理模式
              </el-tag>
            </div>

            <div class="header-right">
              <el-select
                v-model="diagnosisType"
                placeholder="请选择检测部位"
                style="width: 220px"
                effect="dark"
              >
                <template #prefix>
                  <el-icon><Aim /></el-icon>
                </template>

                <el-option label="🫁 肺部 CT (Lung)" value="lung">
                  <span style="float: left">🫁 肺部 CT (Lung)</span>
                  <span style="float: right; color: var(--el-color-success); font-size: 12px;">已就绪</span>
                </el-option>

                <el-option label="🧠 脑部 MRI (Brain)" value="brain" disabled>
                  <span style="float: left; opacity: 0.6;">🧠 脑部 MRI (Brain)</span>
                  <span style="float: right; color: var(--el-text-color-secondary); font-size: 12px;">研发中...</span>
                </el-option>

                <el-option label="🩸 肝脏 CT (Liver)" value="liver" disabled>
                   <span style="float: left; opacity: 0.6;">🩸 肝脏 CT (Liver)</span>
                   <span style="float: right; color: var(--el-text-color-secondary); font-size: 12px;">研发中...</span>
                </el-option>

                <el-option label="🎀 乳腺 X-Ray (Breast)" value="breast" disabled>
                   <span style="float: left; opacity: 0.6;">🎀 乳腺 X-Ray</span>
                   <span style="float: right; color: var(--el-text-color-secondary); font-size: 12px;">研发中...</span>
                </el-option>
              </el-select>
            </div>
          </div>
        </template>

        <div
          class="upload-area"
          @dragover.prevent
          @drop.prevent="onDrop"
          @click="triggerFileInput"
        >
          <el-icon :size="60" color="#409EFF" class="upload-icon"><UploadFilled /></el-icon>
          <div class="upload-text">
            将影像文件拖拽至此，或 <em>点击上传</em>
            <div class="sub-text">支持多选 / 批量上传 (.npy, .dcm, .jpg, .png)</div>
          </div>
          <input
            type="file"
            ref="fileInputRef"
            @change="onFileChange"
            accept=".npy,.jpg,.jpeg,.png,.bmp,.dcm"
            style="display: none;"
            multiple
          />
        </div>

        <transition name="el-zoom-in-top">
          <div v-if="filesList.length > 0" class="batch-info">
            <div class="batch-header">
              <span><el-icon><Files /></el-icon> 已加载 {{ filesList.length }} 个待诊断序列</span>
              <el-button type="danger" link @click="clearFiles" :disabled="loading">清空列表</el-button>
            </div>

            <el-progress
              v-if="loading || processedCount > 0"
              :percentage="progressPercentage"
              :status="progressStatus"
              :stroke-width="15"
              striped
              striped-flow
              :format="progressFormat"
              style="margin: 15px 0;"
            />
          </div>
        </transition>

        <el-button
          type="primary"
          size="large"
          class="analyze-btn"
          :loading="loading"
          :disabled="filesList.length === 0"
          @click="startBatchAnalysis"
          round
        >
          {{ loading ? `AI 正在分析影像特征 (${processedCount}/${filesList.length})...` : '启动智能诊断引擎' }}
        </el-button>

        <transition name="el-fade-in">
          <div v-if="!loading && results.length === 1" class="result-section">
            <el-divider content-position="left">诊断报告 (Report)</el-divider>
            <div class="result-badges">
              <el-tag
                :type="results[0].diagnosis === '恶性高风险' ? 'danger' : 'success'"
                effect="dark" size="large" class="diagnosis-tag"
              >
                {{ results[0].diagnosis }}
              </el-tag>
              <span class="prob-text">AI 置信度: <strong>{{ (results[0].probability * 100).toFixed(2) }}%</strong></span>
            </div>
            <div v-if="results[0].has_nodule" class="image-wrapper">
              <p class="img-title">病灶热力图与分割掩膜</p>
              <el-image
                :src="results[0].report_url"
                fit="contain"
                class="report-image"
                :preview-src-list="[results[0].report_url]"
                hide-on-click-modal
              />
            </div>
            <el-alert v-else title="AI 未在当前影像中发现明显结节特征" type="success" :closable="false" show-icon style="margin-top: 20px;" />
          </div>
        </transition>

        <transition name="el-fade-in">
          <div v-if="!loading && results.length > 1" class="result-section">
            <el-divider content-position="left">批量诊断报告 (Batch Report)</el-divider>
            <el-table :data="results" style="width: 100%" max-height="400" border>
              <el-table-column prop="fileName" label="影像文件名" min-width="180" />
              <el-table-column prop="diagnosis" label="AI 诊断结论" width="160">
                <template #default="scope">
                  <el-tag :type="scope.row.diagnosis === '恶性高风险' ? 'danger' : 'success'" effect="light">
                    {{ scope.row.diagnosis }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="恶性概率" width="120">
                <template #default="scope">
                  <span :style="{ color: scope.row.probability > 0.5 ? '#F56C6C' : '#67C23A', fontWeight: 'bold' }">
                    {{ (scope.row.probability * 100).toFixed(2) }}%
                  </span>
                </template>
              </el-table-column>
              <el-table-column label="详细报告" width="120" fixed="right" align="center">
                <template #default="scope">
                  <el-button type="primary" link size="small" v-if="scope.row.has_nodule" @click="openImage(scope.row.report_url)">
                    查看影像
                  </el-button>
                  <span v-else style="color: var(--el-text-color-placeholder); font-size:12px">无病灶</span>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </transition>

      </el-card>
    </div>

    <el-dialog v-model="dialogVisible" width="60%" title="AI 诊断影像详情" top="5vh">
      <div style="text-align: center; background: #000; padding: 10px; border-radius: 4px;">
        <img :src="previewUrl" style="max-width: 100%; max-height: 70vh;" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { UploadFilled, Files, Aim } from '@element-plus/icons-vue'

const diagnosisType = ref('lung') // 🔥 默认选中肺部，其他部位 disabled
const fileInputRef = ref(null)
const filesList = ref([])
const loading = ref(false)
const results = ref([])
const processedCount = ref(0)

const dialogVisible = ref(false)
const previewUrl = ref('')

const progressPercentage = computed(() => {
  if (filesList.value.length === 0) return 0
  return Math.floor((processedCount.value / filesList.value.length) * 100)
})
const progressStatus = computed(() => progressPercentage.value === 100 ? 'success' : '')
const progressFormat = (percentage) => percentage === 100 ? '分析完成' : `${processedCount.value}/${filesList.value.length}`

const triggerFileInput = () => fileInputRef.value.click()

const handleFiles = (files) => {
  const allowedExtensions = ['npy', 'jpg', 'jpeg', 'png', 'bmp', 'dcm']
  const newFiles = Array.from(files).filter(file => {
    const ext = file.name.split('.').pop().toLowerCase()
    return allowedExtensions.includes(ext)
  })

  if (newFiles.length < files.length) {
    ElMessage.warning('部分不支持的文件格式已被自动过滤')
  }

  filesList.value = newFiles
  results.value = []
  processedCount.value = 0
}

const onFileChange = (e) => { if (e.target.files) handleFiles(e.target.files) }
const onDrop = (e) => { if (e.dataTransfer.files) handleFiles(e.dataTransfer.files) }
const clearFiles = () => { filesList.value = []; results.value = []; processedCount.value = 0 }

const startBatchAnalysis = async () => {
  loading.value = true
  results.value = []
  processedCount.value = 0
  const userId = localStorage.getItem('user_id')

  for (const file of filesList.value) {
    const formData = new FormData()
    formData.append('file', file)
    if (userId) formData.append('user_id', userId)

    try {
      const response = await axios.post('http://localhost:5000/predict', formData)
      const data = response.data

      results.value.push({
        ...data,
        fileName: file.name
      })
    } catch (error) {
      console.error(error)
      results.value.push({
        fileName: file.name,
        diagnosis: '检测失败',
        probability: 0,
        has_nodule: false,
        error: true
      })
    } finally {
      processedCount.value++
    }
  }

  loading.value = false
  ElMessage.success(`批量诊断完成，共处理 ${filesList.value.length} 张影像`)
}

const openImage = (url) => {
  previewUrl.value = url
  dialogVisible.value = true
}
</script>

<style scoped>
.home-container {
  min-height: calc(100vh - 60px);
  padding-top: 40px;
  display: flex;
  justify-content: center;
}
.diagnostic-card {
  width: 950px;
  height: fit-content;
  padding-bottom: 20px;
  transition: all 0.3s ease;
}

/* 🔥 头部布局优化：左侧标题，右侧下拉框 */
.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 40px;
}
.header-left {
  font-size: 20px;
  font-weight: 800;
  display: flex;
  align-items: center;
  color: var(--el-text-color-primary);
}

.upload-area {
  border: 2px dashed var(--el-border-color);
  border-radius: 12px;
  cursor: pointer;
  padding: 50px 0;
  text-align: center;
  transition: all 0.3s;
  background-color: rgba(128, 128, 128, 0.02);
  margin-top: 15px;
}
.upload-area:hover {
  border-color: #409EFF;
  background-color: rgba(64,158,255,0.05);
  transform: scale(1.01);
}
.upload-icon {
  margin-bottom: 15px;
  transition: transform 0.3s;
}
.upload-area:hover .upload-icon {
  transform: translateY(-5px);
}
.upload-text { margin-top: 10px; color: var(--el-text-color-regular); font-size: 15px; }
.upload-text em { color: #409EFF; font-style: normal; font-weight: bold; }
.sub-text { font-size: 12px; color: var(--el-text-color-secondary); margin-top: 8px; }

.batch-info { margin-top: 25px; padding: 0 10px; }
.batch-header { display: flex; justify-content: space-between; font-size: 14px; color: var(--el-text-color-regular); margin-bottom: 10px; }

.analyze-btn {
  width: 100%;
  margin-top: 30px;
  font-size: 16px;
  letter-spacing: 1px;
  font-weight: 700;
  height: 50px;
  background: linear-gradient(90deg, #409EFF, #3b82f6);
  border: none;
  box-shadow: 0 4px 15px rgba(64, 158, 255, 0.3);
}
.analyze-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(64, 158, 255, 0.4);
}
.analyze-btn:disabled {
  background: var(--el-disabled-bg-color);
  box-shadow: none;
  transform: none;
}

.result-section { margin-top: 40px; }
.result-badges { display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px; padding: 0 20px; }
.diagnosis-tag { font-size: 18px; padding: 20px 30px; letter-spacing: 1px; }
.prob-text { font-size: 16px; color: var(--el-text-color-regular); }

.image-wrapper {
  text-align: center;
  background: rgba(0,0,0,0.03);
  padding: 20px;
  border-radius: 12px;
  border: 1px solid var(--el-border-color-lighter);
}
.img-title {
  margin-bottom: 15px;
  font-weight: bold;
  color: var(--el-text-color-secondary);
  font-size: 14px;
}
.report-image { max-width: 100%; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
</style>
