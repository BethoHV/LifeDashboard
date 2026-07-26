<script setup>
import ShoppingList from './components/ShoppingList.vue'
</script>

<template>
  <div class="layout">
    <main class="center-area">
      <h1>LifeDashboard</h1>
      <p class="placeholder">Calendário e lembretes em breve...</p>
    </main>
    <aside class="right-panel">
      <ShoppingList />
    </aside>
  </div>
</template>

<style scoped>
.layout {
  display: flex;
  min-height: 100vh;
}

.center-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.center-area h1 {
  font-size: 36px;
  color: var(--text-h);
  margin: 0 0 8px;
}

.placeholder {
  color: var(--text);
  opacity: 0.5;
  font-size: 15px;
}

.right-panel {
  width: 320px;
  padding: 20px;
  border-left: 1px solid var(--border);
  display: flex;
  align-items: flex-start;
  justify-content: center;
}
</style>
