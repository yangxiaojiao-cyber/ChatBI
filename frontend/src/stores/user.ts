import { defineStore } from 'pinia'
import { ref } from 'vue'
import { loginApi } from '../services/api'

interface UserInfo {
  user_id: number
  username: string
  token: string
}

export const useUserStore = defineStore('user', () => {
  const userInfo = ref<UserInfo | null>(null)
  const isLoggedIn = ref(false)

  // 初始化：从 localStorage 恢复登录状态
  function init() {
    const token = localStorage.getItem('chatbi_token')
    const userStr = localStorage.getItem('chatbi_user')
    if (token && userStr) {
      try {
        userInfo.value = JSON.parse(userStr)
        isLoggedIn.value = true
      } catch {
        logout()
      }
    }
  }

  async function login(username: string) {
    const res: any = await loginApi(username)
    const data = res.data
    userInfo.value = data
    isLoggedIn.value = true
    localStorage.setItem('chatbi_token', data.token)
    localStorage.setItem('chatbi_user', JSON.stringify(data))
    return data
  }

  function logout() {
    userInfo.value = null
    isLoggedIn.value = false
    localStorage.removeItem('chatbi_token')
    localStorage.removeItem('chatbi_user')
  }

  return { userInfo, isLoggedIn, init, login, logout }
})
