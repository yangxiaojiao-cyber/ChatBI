<template>
  <div class="rating-buttons">
    <el-button
      :type="currentRating === 'up' ? 'primary' : 'default'"
      :icon="iconUp"
      circle
      size="small"
      @click="handleRate('up')"
    />
    <el-button
      :type="currentRating === 'down' ? 'danger' : 'default'"
      :icon="iconDown"
      circle
      size="small"
      @click="handleRate('down')"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, watch, shallowRef } from 'vue'
import { ElMessage } from 'element-plus'
import { useMessageStore } from '../../stores/message'

// 使用图标
import { Top, Bottom } from '@element-plus/icons-vue'

const iconUp = shallowRef(Top)
const iconDown = shallowRef(Bottom)

const props = defineProps<{
  messageId: number
  rating: string | null
}>()

const messageStore = useMessageStore()
const currentRating = ref(props.rating)

watch(() => props.rating, (val) => {
  currentRating.value = val
})

async function handleRate(rating: 'up' | 'down') {
  try {
    await messageStore.rateMessage(props.messageId, rating)
    currentRating.value = rating
  } catch (e: any) {
    ElMessage.error(e.message || '评价失败')
  }
}
</script>

<style scoped>
.rating-buttons {
  display: flex;
  gap: 4px;
  margin-top: 8px;
}
</style>
