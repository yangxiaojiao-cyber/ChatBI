<template>
  <div class="chat-input-area">
    <!-- 文件预览 -->
    <div v-if="selectedFile" class="file-preview">
      <div class="file-card">
        <el-icon :size="18" color="#3B82F6"><Document /></el-icon>
        <div class="file-info">
          <span class="file-name">{{ selectedFile.name }}</span>
          <span class="file-size">{{ formatSize(selectedFile.size) }}</span>
        </div>
        <button class="file-remove" @click="removeFile" title="移除文件">
          <el-icon :size="14"><Close /></el-icon>
        </button>
      </div>
    </div>

    <div class="input-row">
      <!-- 上传按钮 -->
      <label class="upload-btn" title="上传文件">
        <el-icon :size="18"><UploadFilled /></el-icon>
        <input
          type="file"
          accept=".xlsx,.xls,.csv"
          @change="handleFileSelect"
          style="display: none;"
        />
      </label>

      <!-- 输入框 -->
      <el-input
        v-model="inputText"
        placeholder="请输入问题，支持上传 Excel / CSV 文件进行智能分析..."
        :autosize="{ minRows: 1, maxRows: 4 }"
        type="textarea"
        resize="none"
        @keydown="handleKeydown"
        :disabled="messageStore.sending"
      />

      <!-- 发送按钮 -->
      <button
        class="send-btn"
        :class="{ active: canSend }"
        :disabled="!canSend || messageStore.sending"
        @click="handleSend"
        title="发送消息"
      >
        <el-icon :size="18"><Promotion /></el-icon>
      </button>
    </div>

    <div class="input-hint">
      <span>Enter 发送 / Shift+Enter 换行</span>
      <span>支持 .xlsx .csv 文件 (最大 20MB)</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { Document, Close, UploadFilled, Promotion } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useMessageStore } from '../../stores/message'
import { useConversationStore } from '../../stores/conversation'
import { uploadFileApi } from '../../services/api'

const messageStore = useMessageStore()
const conversationStore = useConversationStore()

const inputText = ref('')
const selectedFile = ref<File | null>(null)

const canSend = computed(() => {
  return inputText.value.trim() || selectedFile.value
})

function formatSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

function handleFileSelect(e: Event) {
  const target = e.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return

  if (file.size > 20 * 1024 * 1024) {
    ElMessage.warning('文件大小不能超过 20MB')
    target.value = ''
    return
  }

  const ext = file.name.split('.').pop()?.toLowerCase()
  if (!['xlsx', 'xls', 'csv'].includes(ext || '')) {
    ElMessage.warning('仅支持 .xlsx .xls .csv 文件')
    target.value = ''
    return
  }

  selectedFile.value = file
  target.value = ''
}

function removeFile() {
  selectedFile.value = null
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSend()
  }
}

async function handleSend() {
  if (!canSend.value || messageStore.sending) return

  const text = inputText.value.trim()
  const file = selectedFile.value

  if (!conversationStore.currentConversation) {
    await conversationStore.createConversation()
  }

  const fileName = file?.name || undefined

  inputText.value = ''
  selectedFile.value = null

  const convId = conversationStore.currentConversation!.id
  let fileId: number | null = null

  // 如果有文件，先上传获取 file_id
  if (file) {
    try {
      const uploadRes: any = await uploadFileApi(file, convId)
      fileId = uploadRes.data?.file_id || null
    } catch (e: any) {
      ElMessage.error(e.message || '文件上传失败')
      return
    }
  }

  try {
    await messageStore.sendMessage(convId, text || '请分析这个文件', fileId, fileName)
  } catch {
    // 错误已在 store 中处理并展示
  }
}
</script>

<style scoped>
.chat-input-area {
  padding: 12px 20px 14px;
  background: var(--bg-surface);
  border-top: 1px solid var(--border-color);
}

.file-preview {
  margin-bottom: 10px;
}

.file-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  max-width: 300px;
}

.file-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.file-name {
  font-size: 13px;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-size {
  font-size: 11px;
  color: var(--text-muted);
}

.file-remove {
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.15s;
  display: flex;
}

.file-remove:hover {
  color: var(--danger);
  background: rgba(239, 68, 68, 0.1);
}

.input-row {
  display: flex;
  align-items: flex-end;
  gap: 10px;
}

.upload-btn {
  flex-shrink: 0;
  width: 38px;
  height: 38px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border-color);
  background: var(--bg-elevated);
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.upload-btn:hover {
  border-color: var(--border-active);
  color: var(--primary);
  background: rgba(59, 130, 246, 0.06);
}

.input-row :deep(.el-textarea__inner) {
  min-height: 38px !important;
  padding: 8px 14px;
  border-radius: var(--radius-sm);
  font-size: 14px;
  line-height: 1.5;
}

.send-btn {
  flex-shrink: 0;
  width: 38px;
  height: 38px;
  border-radius: var(--radius-sm);
  border: none;
  background: var(--bg-elevated);
  color: var(--text-muted);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: not-allowed;
  transition: all 0.2s;
}

.send-btn.active {
  background: var(--primary);
  color: #fff;
  cursor: pointer;
  box-shadow: 0 2px 8px var(--primary-glow);
}

.send-btn.active:hover {
  background: var(--primary-hover);
}

.input-hint {
  display: flex;
  justify-content: space-between;
  padding-top: 6px;
  font-size: 11px;
  color: var(--text-muted);
}
</style>
