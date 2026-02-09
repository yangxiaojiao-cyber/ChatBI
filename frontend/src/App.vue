<template>
  <div id="app-container">
    <AppHeader v-if="showHeader" />
    <router-view />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppHeader from './components/common/AppHeader.vue'

const route = useRoute()
const showHeader = computed(() => route.path !== '/login')
</script>

<style scoped>
#app-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}
</style>
