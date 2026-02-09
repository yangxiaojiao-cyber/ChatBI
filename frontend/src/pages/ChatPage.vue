<template>
  <div class="chat-page">
    <ChatSidebar />
    <div class="chat-main">
      <template v-if="conversationStore.currentConversation">
        <ChatArea />
        <ChatInput />
      </template>
      <div v-else class="no-selection">
        <div class="no-sel-icon">
          <el-icon :size="36" color="#3B82F6"><ChatDotRound /></el-icon>
        </div>
        <div class="no-sel-title">请选择或创建一个对话</div>
        <div class="no-sel-desc">点击左侧「新建对话」开始数据分析</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { watch, onMounted } from 'vue'
import { ChatDotRound } from '@element-plus/icons-vue'
import ChatSidebar from '../components/chat/ChatSidebar.vue'
import ChatArea from '../components/chat/ChatArea.vue'
import ChatInput from '../components/chat/ChatInput.vue'
import { useConversationStore } from '../stores/conversation'
import { useMessageStore } from '../stores/message'

const conversationStore = useConversationStore()
const messageStore = useMessageStore()

onMounted(async () => {
  await conversationStore.loadConversations()
  if (conversationStore.conversations.length > 0 && !conversationStore.currentConversation) {
    const first = conversationStore.conversations[0]
    if (first) conversationStore.selectConversation(first)
  }
})

watch(
  () => conversationStore.currentConversation?.id,
  async (newId) => {
    if (newId) {
      await messageStore.loadMessages(newId)
    } else {
      messageStore.clearMessages()
    }
  }
)
</script>

<style scoped>
.chat-page {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  background: var(--bg-base);
}

.no-selection {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--text-muted);
}

.no-sel-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 18px;
}

.no-sel-title {
  font-size: 16px;
  color: var(--text-secondary);
  margin-bottom: 6px;
  font-weight: 500;
}

.no-sel-desc {
  font-size: 13px;
  color: var(--text-muted);
}
</style>
