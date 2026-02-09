<template>
  <div class="chat-area">
    <div class="messages-container" ref="messagesRef">
      <!-- 空状态 -->
      <div v-if="!messageStore.loading && messageStore.messages.length === 0" class="empty-state">
        <div class="empty-graphic">
          <el-icon :size="40" color="#3B82F6"><DataAnalysis /></el-icon>
        </div>
        <div class="empty-title">上传数据文件，或直接提问</div>
        <div class="empty-desc">支持 Excel / CSV 文件，AI 将自动分析并生成可视化图表</div>
        <div class="empty-tags">
          <span class="tag">趋势分析</span>
          <span class="tag">数据对比</span>
          <span class="tag">智能图表</span>
        </div>
      </div>

      <!-- 消息列表 -->
      <MessageBubble
        v-for="msg in messageStore.messages"
        :key="msg.id"
        :message="msg"
      />

      <!-- AI 思考中 -->
      <div v-if="messageStore.sending" class="thinking">
        <div class="thinking-avatar">
          <el-icon :size="18" color="#3B82F6"><DataAnalysis /></el-icon>
        </div>
        <div class="thinking-bubble">
          <div class="thinking-dots">
            <span></span><span></span><span></span>
          </div>
          <span class="thinking-text">正在分析中...</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { DataAnalysis } from '@element-plus/icons-vue'
import { useMessageStore } from '../../stores/message'
import MessageBubble from './MessageBubble.vue'

const messageStore = useMessageStore()
const messagesRef = ref<HTMLElement | null>(null)

function scrollToBottom() {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

watch(() => messageStore.messages.length, scrollToBottom)
watch(() => messageStore.sending, scrollToBottom)
</script>

<style scoped>
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px 0;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
  animation: fadeIn 0.5s ease;
}

.empty-graphic {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20px;
}

.empty-title {
  font-size: 17px;
  color: var(--text-primary);
  font-weight: 600;
  margin-bottom: 8px;
}

.empty-desc {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 20px;
}

.empty-tags {
  display: flex;
  gap: 8px;
}

.tag {
  padding: 4px 12px;
  border-radius: var(--radius-full);
  background: var(--bg-elevated);
  border: 1px solid var(--border-color);
  font-size: 12px;
  color: var(--text-secondary);
}

.thinking {
  display: flex;
  gap: 12px;
  padding: 12px 20px;
  align-items: flex-start;
  animation: fadeIn 0.3s ease;
}

.thinking-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.thinking-bubble {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 16px;
  background: var(--bg-surface);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 13px;
}

.thinking-dots {
  display: flex;
  gap: 4px;
}

.thinking-dots span {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--primary);
  animation: dot-blink 1.4s infinite ease-in-out both;
}

.thinking-dots span:nth-child(1) { animation-delay: 0s; }
.thinking-dots span:nth-child(2) { animation-delay: 0.2s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes dot-blink {
  0%, 80%, 100% { opacity: 0.2; transform: scale(0.8); }
  40% { opacity: 1; transform: scale(1); }
}
</style>
