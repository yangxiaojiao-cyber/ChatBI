import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getMessagesApi, sendMessageApi, rateMessageApi } from '../services/api'

export interface MessageItem {
  id: number
  conversation_id: number
  role: 'user' | 'assistant'
  content: string
  chart_data: any[] | null
  rating: string | null
  file_info: any | null
  created_at: string
}

export const useMessageStore = defineStore('message', () => {
  const messages = ref<MessageItem[]>([])
  const loading = ref(false)
  const sending = ref(false)

  async function loadMessages(conversationId: number) {
    loading.value = true
    try {
      const res: any = await getMessagesApi(conversationId)
      messages.value = res.data || []
    } catch (e) {
      console.error('Failed to load messages', e)
      messages.value = []
    } finally {
      loading.value = false
    }
  }

  async function sendMessage(conversationId: number, content: string, fileId?: number | null, fileName?: string) {
    // 立即展示用户消息（乐观更新）
    const tempId = -Date.now()
    const tempUserMsg: MessageItem = {
      id: tempId,
      conversation_id: conversationId,
      role: 'user',
      content: content,
      chart_data: null,
      rating: null,
      file_info: fileName ? { original_name: fileName } : null,
      created_at: new Date().toISOString(),
    }
    messages.value.push(tempUserMsg)

    sending.value = true
    try {
      const res: any = await sendMessageApi(conversationId, content, fileId)
      const data = res.data

      // 用真实的用户消息替换临时消息
      const tempIdx = messages.value.findIndex((m) => m.id === tempId)
      if (tempIdx !== -1) {
        messages.value.splice(tempIdx, 1, data.user_message)
      }

      // 添加 AI 回复
      messages.value.push(data.assistant_message)
      return data
    } catch (e: any) {
      // 发送失败时，保留用户消息但添加错误提示
      const errorMsg: MessageItem = {
        id: -Date.now() - 1,
        conversation_id: conversationId,
        role: 'assistant',
        content: `⚠️ **发送失败**: ${e.message || '请稍后重试'}`,
        chart_data: null,
        rating: null,
        file_info: null,
        created_at: new Date().toISOString(),
      }
      messages.value.push(errorMsg)
      throw e
    } finally {
      sending.value = false
    }
  }

  async function rateMessage(messageId: number, rating: 'up' | 'down') {
    const res: any = await rateMessageApi(messageId, rating)
    // 更新本地消息评价状态
    const msg = messages.value.find((m) => m.id === messageId)
    if (msg) {
      msg.rating = res.data.rating
    }
    return res.data
  }

  function clearMessages() {
    messages.value = []
  }

  return { messages, loading, sending, loadMessages, sendMessage, rateMessage, clearMessages }
})
