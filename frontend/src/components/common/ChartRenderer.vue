<template>
  <div class="chart-wrapper">
    <div v-if="isEmpty" class="chart-empty">
      <el-icon :size="24" color="#64748B"><PieChart /></el-icon>
      <span>图表数据为空</span>
    </div>
    <div v-else class="chart-renderer" ref="chartRef" :style="{ height: height + 'px' }"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { PieChart } from '@element-plus/icons-vue'

const props = withDefaults(defineProps<{
  option: Record<string, any>
  height?: number
}>(), {
  height: 360
})

const chartRef = ref<HTMLElement | null>(null)
let chartInstance: echarts.ECharts | null = null

const isEmpty = computed(() => {
  if (!props.option) return true
  const series = props.option.series
  if (!Array.isArray(series) || series.length === 0) return false
  return series.every((s: any) => {
    const data = s?.data
    return !data || (Array.isArray(data) && data.length === 0)
  })
})

// 深色主题
const darkThemeOverrides: Record<string, any> = {
  backgroundColor: 'transparent',
  textStyle: { color: '#94A3B8' },
  title: {
    textStyle: { color: '#E2E8F0', fontSize: 14, fontWeight: 600 },
    subtextStyle: { color: '#64748B' },
  },
  legend: {
    textStyle: { color: '#94A3B8' },
    pageTextStyle: { color: '#94A3B8' },
  },
  tooltip: {
    backgroundColor: 'rgba(17, 24, 39, 0.95)',
    borderColor: 'rgba(255, 255, 255, 0.08)',
    textStyle: { color: '#E2E8F0' },
  },
  xAxis: {
    axisLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    axisTick: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    axisLabel: { color: '#94A3B8' },
    splitLine: { lineStyle: { color: 'rgba(255,255,255,0.04)' } },
  },
  yAxis: {
    axisLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    axisTick: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
    axisLabel: { color: '#94A3B8' },
    splitLine: { lineStyle: { color: 'rgba(255,255,255,0.04)' } },
  },
}

function mergeTheme(option: Record<string, any>): Record<string, any> {
  const merged = JSON.parse(JSON.stringify(option))

  // 覆盖通用项
  merged.backgroundColor = 'transparent'
  if (!merged.color) {
    merged.color = ['#3B82F6', '#06B6D4', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#14B8A6']
  }

  // title
  if (merged.title) {
    merged.title = {
      ...merged.title,
      ...darkThemeOverrides.title,
      text: merged.title.text,
      subtext: merged.title.subtext,
    }
  }

  // tooltip
  merged.tooltip = { ...darkThemeOverrides.tooltip, ...(merged.tooltip || {}) }

  // legend
  if (merged.legend) {
    merged.legend = {
      ...merged.legend,
      textStyle: darkThemeOverrides.legend.textStyle,
    }
  }

  // axes
  const axisTypes = ['xAxis', 'yAxis'] as const
  for (const axis of axisTypes) {
    const axisVal = merged[axis]
    if (axisVal) {
      const items = Array.isArray(axisVal) ? axisVal : [axisVal]
      items.forEach((item: any) => {
        Object.assign(item, {
          axisLine: { ...(item.axisLine || {}), lineStyle: darkThemeOverrides[axis].axisLine.lineStyle },
          axisTick: { ...(item.axisTick || {}), lineStyle: darkThemeOverrides[axis].axisTick.lineStyle },
          axisLabel: { ...(item.axisLabel || {}), color: darkThemeOverrides[axis].axisLabel.color },
          splitLine: { ...(item.splitLine || {}), lineStyle: darkThemeOverrides[axis].splitLine.lineStyle },
        })
      })
      merged[axis] = Array.isArray(axisVal) ? items : items[0]
    }
  }

  return merged
}

function initChart() {
  if (!chartRef.value || isEmpty.value) return

  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(chartRef.value)
  const themedOption = mergeTheme(props.option)
  chartInstance.setOption(themedOption, true)
}

function handleResize() {
  chartInstance?.resize()
}

watch(() => props.option, () => {
  nextTick(initChart)
}, { deep: true })

onMounted(() => {
  setTimeout(() => {
    nextTick(initChart)
  }, 100)
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chartInstance?.dispose()
  chartInstance = null
})
</script>

<style scoped>
.chart-wrapper {
  width: 100%;
  min-width: 300px;
}

.chart-renderer {
  width: 100%;
}

.chart-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 80px;
  background: var(--bg-elevated);
  border: 1px dashed var(--border-color);
  border-radius: var(--radius-md);
  color: var(--text-muted);
  font-size: 13px;
}
</style>
