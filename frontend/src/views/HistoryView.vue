<template>
  <div class="history-container">
    <el-card class="box-card">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span>📅 历史诊断档案</span>
          </div>
          <div class="header-right">
            <el-popconfirm
              title="确定要清空所有记录吗？此操作不可恢复！"
              confirm-button-text="确定清空"
              cancel-button-text="取消"
              icon="Warning"
              icon-color="red"
              @confirm="clearAllHistory"
            >
              <template #reference>
                <el-button type="danger" plain :disabled="tableData.length === 0">清空所有记录</el-button>
              </template>
            </el-popconfirm>
            <el-button type="primary" link @click="fetchHistory">刷新列表</el-button>
          </div>
        </div>
      </template>

      <el-table :data="tableData" style="width: 100%" stripe v-loading="loading">
        <el-table-column prop="created_at" label="诊断时间" width="200">
          <template #default="scope">{{ scope.row.created_at }}</template>
        </el-table-column>

        <el-table-column prop="patient_id" label="文件名/病例号" width="220" />

        <el-table-column prop="diagnosis_result" label="AI 结论" width="150">
          <template #default="scope">
            <el-tag :type="scope.row.diagnosis_result === '恶性高风险' ? 'danger' : 'success'">
              {{ scope.row.diagnosis_result }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="probability" label="恶性概率" width="120">
          <template #default="scope">
            <strong>{{ (scope.row.probability * 100).toFixed(2) }}%</strong>
          </template>
        </el-table-column>

        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button type="primary" size="small" link @click="viewReport(scope.row.report_url)">
              查看影像
            </el-button>

            <el-popconfirm
              title="确定删除这条记录吗？"
              @confirm="deleteRecord(scope.row.id)"
            >
              <template #reference>
                <el-button type="danger" size="small" link>删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>

        <template #empty>
          <el-empty description="暂无历史记录" />
        </template>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="诊断影像详情" width="50%">
      <img :src="currentImage" style="width: 100%; border-radius: 4px;" alt="Report" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const tableData = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const currentImage = ref('')

// 获取列表
const fetchHistory = async () => {
  const userId = localStorage.getItem('user_id')
  if (!userId) return
  loading.value = true
  try {
    const res = await axios.post('http://localhost:5000/get_history', { user_id: userId })
    if (res.data.success) {
      tableData.value = res.data.history
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('获取历史记录失败')
  } finally {
    loading.value = false
  }
}

// 🔥 删除单条
const deleteRecord = async (id) => {
  try {
    const res = await axios.post('http://localhost:5000/delete_record', { record_id: id })
    if (res.data.success) {
      ElMessage.success('删除成功')
      fetchHistory() // 刷新列表
    }
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

// 🔥 清空所有
const clearAllHistory = async () => {
  const userId = localStorage.getItem('user_id')
  try {
    const res = await axios.post('http://localhost:5000/clear_history', { user_id: userId })
    if (res.data.success) {
      ElMessage.success('已清空所有记录')
      tableData.value = [] // 直接清空前端数组，不必请求后端了
    }
  } catch (error) {
    ElMessage.error('清空失败')
  }
}

const viewReport = (url) => {
  currentImage.value = url
  dialogVisible.value = true
}

onMounted(() => {
  fetchHistory()
})
</script>

<style scoped>
.history-container {
  padding: 40px;
  display: flex;
  justify-content: center;
}
.box-card {
  width: 1100px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
