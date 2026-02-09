<template>
  <header class="app-header">
    <div class="header-left">
      <el-icon :size="20" color="#3B82F6"><DataAnalysis /></el-icon>
      <span class="logo-text">ChatBI</span>
    </div>
    <div class="header-center">
      <div class="nav-tabs">
        <button
          class="nav-tab"
          :class="{ active: activeTab === 'chat' }"
          @click="handleTabChange('chat')"
        >
          <el-icon :size="16"><ChatDotRound /></el-icon>
          <span>智能对话</span>
        </button>
        <button
          class="nav-tab"
          :class="{ active: activeTab === 'dashboard' }"
          @click="handleTabChange('dashboard')"
        >
          <el-icon :size="16"><TrendCharts /></el-icon>
          <span>数据看板</span>
        </button>
      </div>
    </div>
    <div class="header-right">
      <el-dropdown @command="handleCommand" trigger="click">
        <button class="user-btn">
          <el-icon :size="16"><UserFilled /></el-icon>
          <span>{{ userStore.userInfo?.username }}</span>
          <el-icon :size="12"><ArrowDown /></el-icon>
        </button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="logout">
              <el-icon><SwitchButton /></el-icon>
              退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </header>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../../stores/user'
import { ChatDotRound, TrendCharts, DataAnalysis, UserFilled, ArrowDown, SwitchButton } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const activeTab = ref(route.path === '/dashboard' ? 'dashboard' : 'chat')

watch(() => route.path, (path) => {
  activeTab.value = path === '/dashboard' ? 'dashboard' : 'chat'
})

function handleTabChange(val: string) {
  router.push(val === 'dashboard' ? '/dashboard' : '/chat')
}

function handleCommand(command: string) {
  if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.app-header {
  height: var(--header-height);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: var(--bg-surface);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
  position: relative;
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo-text {
  font-size: 17px;
  font-weight: 700;
  color: #fff;
  letter-spacing: 0.5px;
}

.header-center {
  display: flex;
  align-items: center;
}

.nav-tabs {
  display: flex;
  gap: 4px;
  background: var(--bg-base);
  border-radius: var(--radius-full);
  padding: 3px;
  border: 1px solid var(--border-color);
}

.nav-tab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 16px;
  border: none;
  border-radius: var(--radius-full);
  background: transparent;
  color: var(--text-muted);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  outline: none;
}

.nav-tab:hover {
  color: var(--text-secondary);
}

.nav-tab.active {
  background: var(--primary);
  color: #fff;
  box-shadow: 0 2px 8px var(--primary-glow);
}

.header-right {
  display: flex;
  align-items: center;
}

.user-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-full);
  background: var(--bg-elevated);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  outline: none;
}

.user-btn:hover {
  border-color: var(--border-active);
  color: var(--text-primary);
}
</style>
