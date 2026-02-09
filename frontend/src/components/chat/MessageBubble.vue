<template>
  <div class="message-bubble" :class="message.role">
    <!-- 用户消息 -->
    <template v-if="message.role === 'user'">
      <div class="bubble-wrap user-wrap">
        <div class="bubble user-bubble">
          <div v-if="message.file_info?.original_name" class="attached-file">
            <el-icon :size="15" color="#3B82F6"><Document /></el-icon>
            <span>{{ message.file_info.original_name }}</span>
          </div>
          <div class="bubble-text">{{ message.content }}</div>
        </div>
        <div class="avatar user-avatar">
          <el-icon :size="16"><UserFilled /></el-icon>
        </div>
      </div>
    </template>

    <!-- AI 消息 -->
    <template v-else>
      <div class="bubble-wrap ai-wrap">
        <div class="avatar ai-avatar">
          <el-icon :size="16" color="#3B82F6"><DataAnalysis /></el-icon>
        </div>
        <div class="bubble ai-bubble">
          <div class="ai-content">
            <template v-for="(seg, idx) in parsedSegments" :key="idx">
              <div
                v-if="seg.type === 'markdown' && seg.content"
                class="markdown-body"
                v-html="renderMarkdown(seg.content)"
              ></div>
              <div v-else-if="seg.type === 'chart'" class="chart-block">
                <ChartRenderer :option="seg.config" :height="360" />
              </div>
            </template>
          </div>
          <!-- 评价按钮 -->
          <div v-if="message.role === 'assistant'" class="rating-bar">
            <button
              class="rate-btn"
              :class="{ active: message.rating === 'up' }"
              @click="handleRate(1)"
              title="有用"
            >
              <svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M7 17V9l-4 2v6h4zm0 0h6.5a2 2 0 002-1.7l1-6A2 2 0 0014.5 7H11V4a2 2 0 00-2-2L7 9"/></svg>
            </button>
            <button
              class="rate-btn"
              :class="{ active: message.rating === 'down' }"
              @click="handleRate(-1)"
              title="无用"
            >
              <svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M13 3v8l4-2V3h-4zm0 0H6.5a2 2 0 00-2 1.7l-1 6A2 2 0 005.5 13H9v3a2 2 0 002 2l2-7"/></svg>
            </button>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { UserFilled, Document, DataAnalysis } from '@element-plus/icons-vue'
import MarkdownIt from 'markdown-it'
import ChartRenderer from '../common/ChartRenderer.vue'
import type { MessageItem } from '../../stores/message'
import api from '../../services/api'

const props = defineProps<{ message: MessageItem }>()

const md = new MarkdownIt({ html: false, linkify: true, breaks: true })

interface Segment {
  type: 'markdown' | 'chart'
  content?: string
  config?: any
}

const parsedSegments = computed<Segment[]>(() => {
  const content = props.message.content || ''
  const segments: Segment[] = []
  const regex = /[ \t]*```echarts\s*\n([\s\S]*?)\n[ \t]*```/g
  let lastIndex = 0
  let match

  while ((match = regex.exec(content)) !== null) {
    if (match.index > lastIndex) {
      const text = content.slice(lastIndex, match.index).trim()
      if (text) segments.push({ type: 'markdown', content: text })
    }
    try {
      const cleaned = match[1]!.trim().split('\n').map((l: string) => l.trim()).join('\n')
      const config = JSON.parse(cleaned)
      segments.push({ type: 'chart', config })
    } catch {
      segments.push({ type: 'markdown', content: match[0] })
    }
    lastIndex = match.index + match[0].length
  }

  if (lastIndex < content.length) {
    const text = content.slice(lastIndex).trim()
    if (text) segments.push({ type: 'markdown', content: text })
  }

  if (segments.length === 0 && content.trim()) {
    segments.push({ type: 'markdown', content: content.trim() })
  }

  return segments
})

function renderMarkdown(text: string): string {
  return md.render(text)
}

async function handleRate(rating: number) {
  const messageId = props.message.id
  const currentRating = props.message.rating
  const ratingStr = rating === 1 ? 'up' : 'down'
  const newRating = currentRating === ratingStr ? null : ratingStr
  try {
    if (newRating) {
      await api.post(`/api/messages/${messageId}/rating`, { rating: newRating })
    }
    ;(props.message as any).rating = newRating
  } catch { /* ignore */ }
}
</script>

<style scoped>
.message-bubble {
  padding: 6px 20px;
  animation: fadeIn 0.3s ease;
}

.bubble-wrap {
  display: flex;
  gap: 12px;
  max-width: 85%;
}

.user-wrap {
  margin-left: auto;
  justify-content: flex-end;
}

.ai-wrap {
  margin-right: auto;
}

.avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
}

.user-avatar {
  background: rgba(59, 130, 246, 0.15);
  border: 1px solid rgba(59, 130, 246, 0.25);
  color: var(--primary);
}

.ai-avatar {
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.15);
}

.bubble {
  border-radius: var(--radius-md);
  min-width: 0;
}

.user-bubble {
  background: var(--primary);
  color: #fff;
  padding: 10px 16px;
  border-bottom-right-radius: 4px;
}

.user-bubble .bubble-text {
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.attached-file {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: var(--radius-sm);
  font-size: 12px;
  margin-bottom: 8px;
}

.ai-bubble {
  background: var(--bg-surface);
  border: 1px solid var(--border-color);
  padding: 14px 18px;
  border-bottom-left-radius: 4px;
  min-width: 200px;
}

.ai-content {
  font-size: 14px;
  line-height: 1.7;
}

.chart-block {
  margin: 14px 0;
  background: var(--bg-base);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 14px;
  min-width: 400px;
}

.rating-bar {
  display: flex;
  gap: 4px;
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid var(--border-subtle);
}

.rate-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-muted);
  cursor: pointer;
  transition: all 0.15s;
}

.rate-btn:hover {
  background: var(--bg-elevated);
  color: var(--text-secondary);
}

.rate-btn.active {
  color: var(--primary);
  background: rgba(59, 130, 246, 0.1);
}
</style>
