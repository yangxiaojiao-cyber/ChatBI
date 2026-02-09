/**
 * 图表配置处理工具。
 */

/**
 * 校验 ECharts 配置是否有效。
 */
export function isValidChartConfig(config: any): boolean {
  if (!config || typeof config !== 'object') return false
  // 至少应该有 series 或 xAxis 或 yAxis 或 type
  return !!(config.series || config.xAxis || config.yAxis || config.type)
}

/**
 * 给图表配置添加默认主题。
 */
export function applyDefaultTheme(config: any): any {
  const defaultConfig = {
    tooltip: { trigger: 'axis' },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true,
    },
    ...config,
  }

  // 确保有 tooltip
  if (!defaultConfig.tooltip) {
    defaultConfig.tooltip = {}
  }

  return defaultConfig
}

/**
 * 从 chart_data 数组中提取图表配置列表。
 */
export function parseChartData(chartData: any[] | null): any[] {
  if (!chartData || !Array.isArray(chartData)) return []
  return chartData
    .map((item: any) => {
      const option = item.option || item.chart_data || item
      if (isValidChartConfig(option)) {
        return {
          title: item.title || '图表',
          option: applyDefaultTheme(option),
        }
      }
      return null
    })
    .filter(Boolean)
}
