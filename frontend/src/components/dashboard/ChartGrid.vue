<template>
  <div class="chart-grid">
    <ChartCard
      v-for="(chart, idx) in charts"
      :key="idx"
      :title="chart.title"
      :chart-data="chart.chart_data"
    />
  </div>
</template>

<script setup lang="ts">
import ChartCard from './ChartCard.vue'

defineProps<{
  charts: Array<{
    title: string
    chart_data: any
    message_id?: number
    created_at?: string
  }>
}>()
</script>

<style scoped>
.chart-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(480px, 1fr));
  gap: 16px;
}

@media (max-width: 1024px) {
  .chart-grid {
    grid-template-columns: 1fr;
  }
}
</style>
