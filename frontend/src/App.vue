/**
 * 根组件
 * 应用程序的顶层组件
 */

<template>
  <div id="app">
    <!-- 标题栏 -->
    <header class="app-header">
      <h1>🚂 机车检修数字孪生系统</h1>
      <div class="connection-status">
        <span
          class="status-indicator"
          :class="{ 'connected': machineStore.isConnected, 'disconnected': !machineStore.isConnected }"
        ></span>
        <span class="status-text">
          {{ machineStore.isConnected ? '已连接' : '未连接' }}
        </span>
      </div>
    </header>

    <!-- 主容器 -->
    <main class="app-main">
      <!-- 左侧：3D 场景 -->
      <section class="scene-container">
        <DigitalTwin ref="digitalTwinRef" />
      </section>

      <!-- 右侧：数据面板 -->
      <aside class="data-panel">
        <div class="panel-section">
          <h2>📊 实时传感器数据</h2>
          <div class="data-display">
            <div class="data-item">
              <label>电压</label>
              <span class="value">{{ machineStore.currentData.voltage?.toFixed(1) || '-' }}</span>
              <span class="unit">V</span>
            </div>
            <div class="data-item">
              <label>振动</label>
              <span class="value">{{ machineStore.currentData.vibration?.toFixed(1) || '-' }}</span>
              <span class="unit">mm/s</span>
            </div>
            <div class="data-item">
              <label>温度</label>
              <span class="value">{{ machineStore.currentData.temperature?.toFixed(1) || '-' }}</span>
              <span class="unit">°C</span>
            </div>
          </div>
        </div>

        <!-- 数据历史 -->
        <div class="panel-section">
          <h2>📈 数据历史</h2>
          <div class="history-list">
            <div
              v-for="(item, index) in machineStore.dataHistory.slice(-5)"
              :key="index"
              class="history-item"
            >
              <span class="time">{{ formatTime(item.timestamp) }}</span>
              <span class="temp-badge" :style="{ backgroundColor: getTempColor(item.temperature) }">
                {{ item.temperature?.toFixed(1) }}°C
              </span>
            </div>
          </div>
        </div>

        <!-- 系统状态 -->
        <div class="panel-section">
          <h2>⚙️ 系统状态</h2>
          <div class="status-list">
            <div class="status-item">
              <span class="label">数据接收</span>
              <span class="badge" :class="machineStore.isConnected ? 'success' : 'error'">
                {{ machineStore.isConnected ? '正常' : '离线' }}
              </span>
            </div>
            <div class="status-item">
              <span class="label">数据条数</span>
              <span class="value">{{ machineStore.dataHistory.length }}</span>
            </div>
          </div>
        </div>
      </aside>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useMachineStore } from './stores/machineStore'
import DigitalTwin from './components/DigitalTwin.vue'

// 获取机车数据存储
const machineStore = useMachineStore()

const digitalTwinRef = ref(null)

/**
 * 格式化时间戳
 */
const formatTime = (isoString) => {
  if (!isoString) return '-'
  const date = new Date(isoString)
  return date.toLocaleTimeString('zh-CN')
}

/**
 * 获取温度对应的颜色
 */
const getTempColor = (temp) => {
  if (!temp) return '#999'
  if (temp > 60) return '#ff4444'  // 红色：高温告警
  if (temp > 50) return '#ffaa00'  // 橙色：温度偏高
  return '#44aa44'  // 绿色：正常
}

/**
 * 初始化 WebSocket 连接
 */
const initWebSocket = () => {
  machineStore.initWebSocket()
}

/**
 * 生命周期：组件挂载
 */
onMounted(() => {
  console.log('应用已挂载，初始化 WebSocket 连接')
  initWebSocket()
})

/**
 * 生命周期：组件卸载
 */
onUnmounted(() => {
  console.log('应用卸载，关闭 WebSocket 连接')
  machineStore.closeWebSocket()
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  display: flex;
  flex-direction: column;
  height: 100vh;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* 头部样式 */
.app-header {
  background: rgba(0, 0, 0, 0.2);
  backdrop-filter: blur(10px);
  color: white;
  padding: 20px 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.app-header h1 {
  font-size: 28px;
  font-weight: 600;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
}

.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.status-indicator.connected {
  background: #44dd44;
  box-shadow: 0 0 8px rgba(68, 221, 68, 0.8);
}

.status-indicator.disconnected {
  background: #dd4444;
  box-shadow: 0 0 8px rgba(221, 68, 68, 0.8);
}

/* 主容器 */
.app-main {
  display: flex;
  flex: 1;
  gap: 20px;
  padding: 20px;
  overflow: hidden;
}

/* 3D 场景容器 */
.scene-container {
  flex: 1;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}

/* 数据面板 */
.data-panel {
  width: 340px;
  background: white;
  border-radius: 12px;
  padding: 20px;
  overflow-y: auto;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.panel-section h2 {
  font-size: 16px;
  color: #333;
  margin-bottom: 12px;
  font-weight: 600;
}

/* 数据显示 */
.data-display {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.data-item {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 16px;
  border-radius: 8px;
  text-align: center;
  transition: transform 0.3s ease;
}

.data-item:hover {
  transform: scale(1.05);
}

.data-item label {
  display: block;
  font-size: 12px;
  opacity: 0.9;
  margin-bottom: 6px;
}

.data-item .value {
  display: block;
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 4px;
}

.data-item .unit {
  display: block;
  font-size: 11px;
  opacity: 0.8;
}

/* 历史列表 */
.history-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 200px;
  overflow-y: auto;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background: #f5f5f5;
  border-radius: 6px;
  font-size: 13px;
}

.history-item .time {
  color: #999;
}

.temp-badge {
  color: white;
  padding: 4px 12px;
  border-radius: 20px;
  font-weight: 600;
  font-size: 12px;
}

/* 状态列表 */
.status-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background: #f5f5f5;
  border-radius: 6px;
}

.status-item .label {
  color: #666;
  font-size: 13px;
}

.badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  color: white;
}

.badge.success {
  background: #44aa44;
}

.badge.error {
  background: #dd4444;
}

/* 滚动条样式 */
.data-panel::-webkit-scrollbar {
  width: 6px;
}

.data-panel::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 10px;
}

.data-panel::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 10px;
}

.data-panel::-webkit-scrollbar-thumb:hover {
  background: #555;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .app-main {
    flex-direction: column;
  }

  .data-panel {
    width: 100%;
    height: 300px;
  }
}
</style>
