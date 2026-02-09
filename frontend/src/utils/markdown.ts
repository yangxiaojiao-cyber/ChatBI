/**
 * Markdown 渲染工具。
 * 将 LLM 回复的 Markdown 文本渲染为 HTML。
 * 识别 ```echarts 代码块并替换为图表占位符。
 */
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
  breaks: true,
})

// 保存原始 fence 渲染器
const defaultFence = md.renderer.rules.fence || function (tokens: any[], idx: number, options: any, _env: any, self: any) {
  return self.renderToken(tokens, idx, options)
}

// 自定义 fence 渲染器：识别 echarts 代码块
md.renderer.rules.fence = (tokens, idx, options, env, self) => {
  const token = tokens[idx]!
  const info = token.info?.trim() ?? ''

  if (info === 'echarts') {
    const content = (token.content ?? '').trim()
    // 输出一个特殊的 div，前端组件会识别并替换为 ECharts 图表
    return `<div class="echarts-placeholder" data-chart='${encodeURIComponent(content)}'></div>`
  }

  return defaultFence(tokens, idx, options, env, self)
}

/**
 * 渲染 Markdown 文本为 HTML。
 */
export function renderMarkdown(text: string): string {
  if (!text) return ''
  return md.render(text)
}

/**
 * 从 Markdown HTML 中提取图表配置。
 */
export function extractChartConfigs(html: string): any[] {
  const charts: any[] = []
  const regex = /data-chart='([^']*)'/g
  let match

  while ((match = regex.exec(html)) !== null) {
    try {
      const decoded = decodeURIComponent(match[1]!)
      const config = JSON.parse(decoded)
      charts.push(config)
    } catch {
      // 跳过无效的 JSON
    }
  }

  return charts
}
