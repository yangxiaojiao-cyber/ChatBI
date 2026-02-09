<template>
  <div class="dashboard-page">
    <!-- 控制栏 -->
    <div class="dashboard-toolbar">
      <div class="toolbar-left">
        <span class="toolbar-label">会话选择</span>
        <el-select
          v-model="selectedConvId"
          placeholder="请选择会话"
          style="width: 260px"
          @change="handleConvChange"
        >
          <el-option
            v-for="conv in conversations"
            :key="conv.id"
            :label="conv.title"
            :value="conv.id"
          />
        </el-select>
      </div>
      <div v-if="dashboardData?.file_info" class="toolbar-meta">
        <div class="meta-chip">
          <el-icon :size="13"><Document /></el-icon>
          <span>{{ dashboardData.file_info.original_name }}</span>
        </div>
        <div v-if="dashboardData.file_info.row_count" class="meta-chip">
          {{ dashboardData.file_info.row_count.toLocaleString() }} 行
        </div>
        <div v-if="dashboardData.file_info.columns" class="meta-chip">
          {{ dashboardData.file_info.columns.length }} 字段
        </div>
      </div>
    </div>

    <!-- 图表区域 -->
    <div class="dashboard-content" v-loading="loading">
      <template v-if="dashboardData && dashboardData.charts.length > 0">
        <ChartGrid :charts="dashboardData.charts" />
      </template>

      <div v-else-if="!loading" class="empty-state">
        <div class="empty-graphic">
          <el-icon :size="40" color="#64748B"><TrendCharts /></el-icon>
        </div>
        <div class="empty-title">{{ selectedConvId ? '该会话暂无分析数据' : '请选择一个会话查看图表' }}</div>
        <div class="empty-desc">在对话中上传 Excel/CSV 文件，AI 会自动生成可视化图表</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Document, TrendCharts } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getConversationsApi, getDashboardApi } from '../services/api'
import ChartGrid from '../components/dashboard/ChartGrid.vue'

interface ConvOption {
  id: number
  title: string
}

const conversations = ref<ConvOption[]>([])
const selectedConvId = ref<number | null>(null)
const dashboardData = ref<any>(null)
const loading = ref(false)

onMounted(async () => {
  try {
    const res: any = await getConversationsApi()
    conversations.value = (res.data || []).map((c: any) => ({ id: c.id, title: c.title }))
    if (conversations.value.length > 0) {
      selectedConvId.value = conversations.value[0]!.id
      await loadDashboard(selectedConvId.value)
    }
  } catch (e: any) {
    ElMessage.error('加载会话列表失败')
  }
})

async function handleConvChange(convId: number) {
  await loadDashboard(convId)
}

async function loadDashboard(convId: number) {
  loading.value = true
  try {
    const res: any = await getDashboardApi(convId)
    dashboardData.value = res.data
  } catch (e: any) {
    dashboardData.value = null
    console.error('Failed to load dashboard', e)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.dashboard-page {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.dashboard-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 24px;
  background: var(--bg-surface);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.toolbar-label {
  font-size: 13px;
  color: var(--text-muted);
  white-space: nowrap;
  letter-spacing: 0.5px;
}

.toolbar-meta {
  display: flex;
  gap: 8px;
}

.meta-chip {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-full);
  font-size: 12px;
  color: var(--text-secondary);
}

.dashboard-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: var(--bg-base);
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
  color: var(--text-muted);
}

.empty-graphic {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  background: var(--bg-surface);
  border: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;
}

.empty-title {
  font-size: 16px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  font-weight: 500;
}

.empty-desc {
  font-size: 13px;
}
</style>
