<template>
  <div class="file-preview">
    <div class="file-icon">
      <el-icon :size="24" color="#1890ff"><Document /></el-icon>
    </div>
    <div class="file-info">
      <span class="file-name">{{ fileName }}</span>
      <span class="file-meta">{{ formatSize(fileSize) }} · {{ fileType.toUpperCase() }}</span>
    </div>
    <el-button
      v-if="removable"
      type="danger"
      :icon="Close"
      circle
      size="small"
      @click="$emit('remove')"
    />
  </div>
</template>

<script setup lang="ts">
import { Document, Close } from '@element-plus/icons-vue'

defineProps<{
  fileName: string
  fileSize: number
  fileType: string
  removable?: boolean
}>()

defineEmits(['remove'])

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}
</script>

<style scoped>
.file-preview {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  background: #f0f7ff;
  border: 1px solid #d6e8fc;
  border-radius: var(--radius-sm);
  max-width: 300px;
}

.file-info {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}

.file-name {
  font-size: 13px;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-meta {
  font-size: 12px;
  color: var(--text-muted);
}
</style>
