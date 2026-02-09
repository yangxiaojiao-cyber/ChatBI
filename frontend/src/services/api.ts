/**
 * Axios 封装 + 所有 API 调用函数
 */
import axios from 'axios'

const api = axios.create({
  baseURL: '',
  timeout: 120000, // LLM 调用可能较慢
  headers: { 'Content-Type': 'application/json' },
})

// 请求拦截器：注入 Token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('chatbi_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器：统一处理错误
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('chatbi_token')
      localStorage.removeItem('chatbi_user')
      window.location.href = '/login'
    }
    const message = error.response?.data?.detail || error.response?.data?.error || error.message || '请求失败'
    return Promise.reject(new Error(message))
  }
)

// ========== 认证 API ==========
export function loginApi(username: string) {
  return api.post('/api/auth/login', { username })
}

// ========== 会话 API ==========
export function getConversationsApi() {
  return api.get('/api/conversations')
}

export function createConversationApi(title?: string) {
  return api.post('/api/conversations', title ? { title } : {})
}

export function deleteConversationApi(id: number) {
  return api.delete(`/api/conversations/${id}`)
}

// ========== 消息 API ==========
export function getMessagesApi(conversationId: number) {
  return api.get(`/api/conversations/${conversationId}/messages`)
}

export function sendMessageApi(conversationId: number, content: string, fileId?: number | null) {
  return api.post(`/api/conversations/${conversationId}/messages`, {
    content,
    file_id: fileId || null,
  })
}

// ========== 文件上传 API ==========
export function uploadFileApi(file: File, conversationId: number) {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('conversation_id', String(conversationId))
  return api.post('/api/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 60000,
  })
}

// ========== 评价 API ==========
export function rateMessageApi(messageId: number, rating: 'up' | 'down') {
  return api.post(`/api/messages/${messageId}/rating`, { rating })
}

// ========== 看板 API ==========
export function getDashboardApi(conversationId: number) {
  return api.get(`/api/dashboard/${conversationId}`)
}

export default api
