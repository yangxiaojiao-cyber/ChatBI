<template>
  <aside class="chat-sidebar">
    <div class="sidebar-header">
      <el-button type="primary" class="new-chat-btn" @click="handleNewChat">
        <el-icon><Plus /></el-icon>
        新建对话
      </el-button>
    </div>
    <div class="sidebar-label">历史会话</div>
    <div class="sidebar-list">
      <div
        v-for="conv in conversationStore.conversations"
        :key="conv.id"
        class="conv-item"
        :class="{ active: conversationStore.currentConversation?.id === conv.id }"
        @click="handleSelect(conv)"
      >
        <el-icon class="conv-icon" :size="14"><ChatDotRound /></el-icon>
        <span class="conv-title">{{ conv.title }}</span>
        <button
          class="delete-btn"
          @click.stop="handleDelete(conv)"
          title="删除会话"
        >
          <el-icon :size="14"><Delete /></el-icon>
        </button>
      </div>
      <div v-if="conversationStore.conversations.length === 0" class="empty-hint">
        <el-icon :size="20" color="#64748B"><ChatDotRound /></el-icon>
        <span>暂无对话记录</span>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { Plus, Delete, ChatDotRound } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useConversationStore, type Conversation } from '../../stores/conversation'
import { useMessageStore } from '../../stores/message'

const conversationStore = useConversationStore()
const messageStore = useMessageStore()

async function handleNewChat() {
  try {
    await conversationStore.createConversation()
    messageStore.clearMessages()
  } catch (e: any) {
    ElMessage.error(e.message || '创建失败')
  }
}

function handleSelect(conv: Conversation) {
  conversationStore.selectConversation(conv)
}

async function handleDelete(conv: Conversation) {
  try {
    await ElMessageBox.confirm(`确定删除「${conv.title}」？`, '确认删除', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await conversationStore.deleteConversation(conv.id)
    messageStore.clearMessages()
    ElMessage.success('已删除')
  } catch { /* cancel */ }
}
</script>

<style scoped>
.chat-sidebar {
  width: 260px;
  height: 100%;
  background: var(--bg-surface);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-header {
  padding: 14px 12px 8px;
}

.new-chat-btn {
  width: 100%;
  font-weight: 500;
}

.sidebar-label {
  padding: 10px 16px 6px;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 1.5px;
  color: var(--text-muted);
  font-weight: 600;
}

.sidebar-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 8px 8px;
}

.conv-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.15s ease;
  margin-bottom: 2px;
  border: 1px solid transparent;
}

.conv-item:hover {
  background: var(--bg-elevated);
  border-color: var(--border-color);
}

.conv-item.active {
  background: rgba(59, 130, 246, 0.1);
  border-color: rgba(59, 130, 246, 0.2);
}

.conv-icon {
  flex-shrink: 0;
  color: var(--text-muted);
}

.conv-item.active .conv-icon {
  color: var(--primary);
}

.conv-title {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13px;
  color: var(--text-secondary);
}

.conv-item.active .conv-title {
  color: var(--text-primary);
}

.delete-btn {
  opacity: 0;
  flex-shrink: 0;
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.15s ease;
  display: flex;
  align-items: center;
}

.delete-btn:hover {
  color: var(--danger);
  background: rgba(239, 68, 68, 0.1);
}

.conv-item:hover .delete-btn {
  opacity: 1;
}

.empty-hint {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: var(--text-muted);
  padding: 40px 0;
  font-size: 13px;
}
</style>
