/**
 * 前端完整实现 - Vue 3 + Three.js 数字孪生可视化系统
 */

// ==================== 应用入口和配置 ====================

// main.js 内容
// import { createApp } from 'vue'
// import { createPinia } from 'pinia'
// import App from './App.vue'
// const app = createApp(App)
// app.use(createPinia())
// app.mount('#app')

// vite.config.js 内容
// import { defineConfig } from 'vite'
// import vue from '@vitejs/plugin-vue'
// export default defineConfig({
//   plugins: [vue()],
//   server: { port: 3000, host: '0.0.0.0' }
// })

// package.json 内容
// {
//   "name": "locomotive-digital-twin",
//   "version": "1.0.0",
//   "type": "module",
//   "scripts": {
//     "dev": "vite",
//     "build": "vite build",
//     "preview": "vite preview"
//   },
//   "dependencies": {
//     "vue": "^3.3.4",
//     "three": "^r156",
//     "pinia": "^2.1.4"
//   }
// }

// ==================== App.vue - 根组件 ====================

/*
<template>
  <div id="app-container" class="app">
    <!-- 标题栏 -->
    <header class="header">
      <h1>🚂 机车检修数字孪生系统</h1>
      <div class="connection-status">
        <span :class="['status-indicator', { connected: isConnected }]"></span>
        {{ isConnected ? '已连接' : '未连接' }}
      </div>
    </header>

    <!-- 主容器 -->
    <main class="main-content">
      <!-- 左侧：3D 孪生模型 -->
      <div class="canvas-container">
        <DigitalTwinView ref="twinView" />
      </div>

      <!-- 右侧：数据面板 -->
      <aside class="data-panel">
        <h2>实时监测数据</h2>

        <!-- 机车信息 -->
        <div class="machine-info">
          <p><strong>机车ID:</strong> {{ machineData.machineId }}</p>
          <p><strong>型号:</strong> {{ machineData.machineType }}</p>
          <p><strong>采样时间:</strong> {{ machineData.timestamp }}</p>
        </div>

        <!-- 传感器数据 -->
        <div class="sensor-data">
          <!-- 电压 -->
          <div class="sensor-item">
            <label>电压 (V)</label>
            <div class="value" :class="sensorStatus.voltage">
              {{ machineData.voltage.toFixed(1) }}
            </div>
            <div class="status-bar">
              <div class="progress" :style="{ width: getVoltagePercent() + '%' }"></div>
            </div>
            <span class="range">220-240V</span>
          </div>

          <!-- 振动 -->
          <div class="sensor-item">
            <label>振动 (mm/s)</label>
            <div class="value" :class="sensorStatus.vibration">
              {{ machineData.vibration.toFixed(2) }}
            </div>
            <div class="status-bar">
              <div class="progress" :style="{ width: getVibrationPercent() + '%' }"></div>
            </div>
            <span class="range">0-10mm/s</span>
          </div>

          <!-- 温度 -->
          <div class="sensor-item">
            <label>温度 (°C)</label>
            <div class="value" :class="sensorStatus.temperature">
              {{ machineData.temperature.toFixed(1) }}
            </div>
            <div class="status-bar">
              <div class="progress" :style="{ width: getTemperaturePercent() + '%' }"></div>
            </div>
            <span class="range">20-80°C</span>
          </div>
        </div>

        <!-- 告警信息 -->
        <div class="alerts" v-if="alerts.length > 0">
          <h3>⚠ 告警信息</h3>
          <div v-for="alert in alerts" :key="alert.id" :class="['alert', alert.level]">
            {{ alert.message }}
          </div>
        </div>

        <!-- 连接统计 -->
        <div class="statistics">
          <p>📊 数据包数: {{ dataPackageCount }}</p>
          <p>🔄 更新频率: {{ updateFrequency }} 次/秒</p>
        </div>
      </aside>
    </main>

    <!-- 页脚 -->
    <footer class="footer">
      <p>© 2024 机车检修数字孪生系统 | WebSocket: {{ wsUrl }}</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import DigitalTwinView from './components/DigitalTwinView.vue'

// 数据引用
const twinView = ref(null)
const isConnected = ref(false)
const wsUrl = ref('ws://localhost:8080/api/ws/machine-data')
const ws = ref(null)
const dataPackageCount = ref(0)
const updateFrequency = ref(0)

// 机车数据
const machineData = ref({
  machineId: 'LOCO-2024-001',
  machineType: 'CRH380D',
  voltage: 230.0,
  vibration: 2.0,
  temperature: 40.0,
  timestamp: new Date().toLocaleString('zh-CN')
})

// 告警列表
const alerts = ref([])

// 传感器状态计算
const sensorStatus = computed(() => ({
  voltage: getVoltageStatus(machineData.value.voltage),
  vibration: getVibrationStatus(machineData.value.vibration),
  temperature: getTemperatureStatus(machineData.value.temperature)
}))

// 生命周期：挂载
onMounted(() => {
  initWebSocket()
})

// 生命周期：卸载
onUnmounted(() => {
  if (ws.value) {
    ws.value.close()
  }
})

// 初始化 WebSocket
function initWebSocket() {
  try {
    ws.value = new WebSocket(wsUrl.value)

    ws.value.onopen = () => {
      isConnected.value = true
      console.log('✓ WebSocket 连接已建立')
    }

    ws.value.onmessage = (event) => {
      handleMessage(event.data)
    }

    ws.value.onerror = (error) => {
      console.error('✗ WebSocket 错误:', error)
      isConnected.value = false
    }

    ws.value.onclose = () => {
      isConnected.value = false
      console.log('✓ WebSocket 连接已关闭')
      // 5 秒后自动重连
      setTimeout(initWebSocket, 5000)
    }
  } catch (error) {
    console.error('✗ WebSocket 初始化失败:', error)
  }
}

// 处理 WebSocket 消息
function handleMessage(data) {
  try {
    const message = JSON.parse(data)

    // 更新机车数据
    machineData.value.voltage = message.sensors.voltage.value
    machineData.value.vibration = message.sensors.vibration.value
    machineData.value.temperature = message.sensors.temperature.value
    machineData.value.timestamp = new Date(message.metadata.timestamp).toLocaleString('zh-CN')

    // 更新数据包计数
    dataPackageCount.value++

    // 更新 3D 模型颜色
    if (twinView.value) {
      twinView.value.updateLocomotiveColor(machineData.value.temperature)
    }

    // 检查告警
    updateAlerts()

  } catch (error) {
    console.error('✗ 消息解析失败:', error)
  }
}

// 更新告警信息
function updateAlerts() {
  alerts.value = []

  if (machineData.value.temperature > 75) {
    alerts.value.push({
      id: 1,
      level: 'critical',
      message: '⚠️ 严重告警：温度过高 (>75°C)，需立即停机检查！'
    })
  } else if (machineData.value.temperature > 60) {
    alerts.value.push({
      id: 1,
      level: 'warning',
      message: '⚠️ 警告：温度偏高 (>60°C)，建议观察'
    })
  }

  if (machineData.value.vibration > 8) {
    alerts.value.push({
      id: 2,
      level: 'critical',
      message: '⚠️ 严重告警：振动过大 (>8mm/s)，可能存在故障！'
    })
  } else if (machineData.value.vibration > 5) {
    alerts.value.push({
      id: 2,
      level: 'warning',
      message: '⚠️ 警告：振动增大 (>5mm/s)，建议检查'
    })
  }
}

// 获取电压百分比
function getVoltagePercent() {
  return ((machineData.value.voltage - 220) / 20) * 100
}

// 获取振动百分比
function getVibrationPercent() {
  return (machineData.value.vibration / 10) * 100
}

// 获取温度百分比
function getTemperaturePercent() {
  return ((machineData.value.temperature - 20) / 60) * 100
}

// 获取电压状态
function getVoltageStatus(voltage) {
  if (voltage < 210 || voltage > 250) return 'critical'
  if (voltage < 215 || voltage > 245) return 'warning'
  return 'normal'
}

// 获取振动状态
function getVibrationStatus(vibration) {
  if (vibration > 8) return 'critical'
  if (vibration > 5) return 'warning'
  return 'normal'
}

// 获取温度状态
function getTemperatureStatus(temperature) {
  if (temperature > 75) return 'critical'
  if (temperature > 60) return 'warning'
  return 'normal'
}
</script>

<style scoped>
.app {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.header {
  background: linear-gradient(90deg, #2c3e50 0%, #34495e 100%);
  color: white;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.header h1 {
  margin: 0;
  font-size: 28px;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.status-indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background-color: #e74c3c;
  animation: blink 1s infinite;
}

.status-indicator.connected {
  background-color: #27ae60;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.main-content {
  display: flex;
  flex: 1;
  gap: 20px;
  padding: 20px;
  overflow: hidden;
}

.canvas-container {
  flex: 1;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.data-panel {
  width: 350px;
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
  overflow-y: auto;
}

.data-panel h2 {
  margin-top: 0;
  color: #2c3e50;
  border-bottom: 2px solid #3498db;
  padding-bottom: 10px;
}

.machine-info {
  background: #ecf0f1;
  padding: 15px;
  border-radius: 8px;
  margin: 15px 0;
  font-size: 13px;
}

.machine-info p {
  margin: 5px 0;
}

.sensor-data {
  margin: 20px 0;
}

.sensor-item {
  margin-bottom: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.sensor-item label {
  font-weight: bold;
  color: #2c3e50;
  display: block;
  margin-bottom: 8px;
}

.sensor-item .value {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 8px;
  padding: 8px;
  border-radius: 4px;
}

.sensor-item .value.normal {
  background: #d4edda;
  color: #155724;
}

.sensor-item .value.warning {
  background: #fff3cd;
  color: #856404;
}

.sensor-item .value.critical {
  background: #f8d7da;
  color: #721c24;
}

.status-bar {
  width: 100%;
  height: 8px;
  background: #e0e0e0;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 5px;
}

.status-bar .progress {
  height: 100%;
  background: linear-gradient(90deg, #27ae60, #f39c12);
  transition: width 0.3s ease;
}

.range {
  font-size: 12px;
  color: #7f8c8d;
}

.alerts {
  margin: 20px 0;
  padding: 15px;
  background: #fff5e6;
  border-left: 4px solid #f39c12;
  border-radius: 8px;
}

.alerts h3 {
  margin: 0 0 10px 0;
}

.alert {
  padding: 8px 0;
  font-size: 13px;
  border-bottom: 1px solid #ffe0cc;
}

.alert:last-child {
  border-bottom: none;
}

.alert.warning {
  color: #856404;
}

.alert.critical {
  color: #721c24;
  font-weight: bold;
}

.statistics {
  margin-top: 20px;
  padding: 15px;
  background: #ecf0f1;
  border-radius: 8px;
  font-size: 13px;
}

.statistics p {
  margin: 5px 0;
}

.footer {
  background: #2c3e50;
  color: #95a5a6;
  padding: 15px;
  text-align: center;
  font-size: 12px;
  border-top: 1px solid #34495e;
}

.footer p {
  margin: 0;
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
  background: #bdc3c7;
  border-radius: 10px;
}

.data-panel::-webkit-scrollbar-thumb:hover {
  background: #95a5a6;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .main-content {
    flex-direction: column;
  }

  .data-panel {
    width: 100%;
    max-height: 350px;
  }
}
</style>
*/

// ==================== DigitalTwinView.vue - 3D 孪生视图 ====================

/*
<template>
  <div class="twin-container">
    <div ref="canvasContainer" class="canvas"></div>
    <div class="info-overlay">
      <p>🚂 数字孪生模型</p>
      <p>温度: {{ temperature.toFixed(1) }}°C</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as THREE from 'three'

const canvasContainer = ref(null)
const temperature = ref(40)
let scene, camera, renderer, locomotive

onMounted(() => {
  initThreeScene()
  animate()
})

// 初始化 Three.js 场景
function initThreeScene() {
  // 创建场景
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0xf0f0f0)

  // 创建摄像机
  const width = canvasContainer.value.clientWidth
  const height = canvasContainer.value.clientHeight
  camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000)
  camera.position.set(5, 5, 5)
  camera.lookAt(0, 0, 0)

  // 创建渲染器
  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setSize(width, height)
  renderer.shadowMap.enabled = true
  canvasContainer.value.appendChild(renderer.domElement)

  // 创建灯光
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.5)
  scene.add(ambientLight)

  const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8)
  directionalLight.position.set(10, 10, 10)
  directionalLight.castShadow = true
  scene.add(directionalLight)

  // 创建地面
  const groundGeometry = new THREE.PlaneGeometry(20, 20)
  const groundMaterial = new THREE.MeshStandardMaterial({ color: 0xcccccc })
  const ground = new THREE.Mesh(groundGeometry, groundMaterial)
  ground.rotation.x = -Math.PI / 2
  ground.receiveShadow = true
  scene.add(ground)

  // 创建机车（长方体）
  const locomotiveGeometry = new THREE.BoxGeometry(4, 3, 2)
  const locomotiveMaterial = new THREE.MeshStandardMaterial({ color: 0x3498db })
  locomotive = new THREE.Mesh(locomotiveGeometry, locomotiveMaterial)
  locomotive.castShadow = true
  locomotive.receiveShadow = true
  scene.add(locomotive)

  // 添加坐标轴辅助
  const axesHelper = new THREE.AxesHelper(5)
  scene.add(axesHelper)

  // 处理窗口大小变化
  window.addEventListener('resize', onWindowResize)
}

// 更新机车颜色
function updateLocomotiveColor(temp) {
  temperature.value = temp

  // 根据温度改变颜色
  let color
  if (temp > 75) {
    color = 0xff3333  // 严重告警：深红色
  } else if (temp > 60) {
    color = 0xff9933  // 警告：橙色
  } else if (temp > 50) {
    color = 0xffcc33  // 注意：黄色
  } else {
    color = 0x3498db  // 正常：蓝色
  }

  locomotive.material.color.setHex(color)
}

// 动画循环
function animate() {
  requestAnimationFrame(animate)

  // 使机车轻微旋转
  locomotive.rotation.y += 0.003

  renderer.render(scene, camera)
}

// 窗口大小变化处理
function onWindowResize() {
  const width = canvasContainer.value.clientWidth
  const height = canvasContainer.value.clientHeight

  camera.aspect = width / height
  camera.updateProjectionMatrix()
  renderer.setSize(width, height)
}

// 暴露方法给父组件
defineExpose({
  updateLocomotiveColor
})
</script>

<style scoped>
.twin-container {
  position: relative;
  width: 100%;
  height: 100%;
}

.canvas {
  width: 100%;
  height: 100%;
}

.info-overlay {
  position: absolute;
  top: 20px;
  left: 20px;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  padding: 15px;
  border-radius: 8px;
  font-size: 14px;
  pointer-events: none;
}

.info-overlay p {
  margin: 5px 0;
}
</style>
*/
