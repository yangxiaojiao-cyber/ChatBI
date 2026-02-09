import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getConversationsApi, createConversationApi, deleteConversationApi } from '../services/api'

export interface Conversation {
  id: number
  title: string
  created_at: string
  updated_at: string
}

export const useConversationStore = defineStore('conversation', () => {
  const conversations = ref<Conversation[]>([])
  const currentConversation = ref<Conversation | null>(null)
  const loading = ref(false)

  async function loadConversations() {
    loading.value = true
    try {
      const res: any = await getConversationsApi()
      conversations.value = res.data || []
    } catch (e) {
      console.error('Failed to load conversations', e)
    } finally {
      loading.value = false
    }
  }

  async function createConversation() {
    const res: any = await createConversationApi()
    const conv = res.data
    conversations.value.unshift(conv)
    currentConversation.value = conv
    return conv
  }

  async function deleteConversation(id: number) {
    await deleteConversationApi(id)
    conversations.value = conversations.value.filter((c) => c.id !== id)
    if (currentConversation.value?.id === id) {
      currentConversation.value = conversations.value[0] || null
    }
  }

  function selectConversation(conv: Conversation) {
    currentConversation.value = conv
  }

  function updateConversationTitle(id: number, title: string) {
    const conv = conversations.value.find((c) => c.id === id)
    if (conv) {
      conv.title = title
    }
    if (currentConversation.value?.id === id) {
      currentConversation.value = { ...currentConversation.value, title }
    }
  }

  return {
    conversations,
    currentConversation,
    loading,
    loadConversations,
    createConversation,
    deleteConversation,
    selectConversation,
    updateConversationTitle,
  }
})
