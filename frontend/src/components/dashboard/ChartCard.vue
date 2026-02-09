<template>
  <div class="chart-card">
    <div class="card-header">
      <div class="card-dot"></div>
      <span class="card-title">{{ title }}</span>
    </div>
    <div class="card-body">
      <ChartRenderer :option="chartData" :height="300" />
    </div>
  </div>
</template>

<script setup lang="ts">
import ChartRenderer from '../common/ChartRenderer.vue'

defineProps<{
  title: string
  chartData: any
}>()
</script>

<style scoped>
.chart-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow: hidden;
  transition: all 0.25s ease;
}

.chart-card:hover {
  border-color: var(--border-active);
  box-shadow: 0 0 20px rgba(59, 130, 246, 0.06);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 18px 0;
}

.card-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--primary);
  box-shadow: 0 0 6px var(--primary-glow);
}

.card-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 0.3px;
}

.card-body {
  padding: 10px 14px 14px;
}
</style>
