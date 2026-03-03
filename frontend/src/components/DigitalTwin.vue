/**
 * 数字孪生 3D 渲染组件
 * 使用 Three.js 在 3D 场景中展示机车模型
 * 实时根据传感器数据改变机车的外观（颜色等）
 */

<template>
  <div class="digital-twin-container">
    <!-- 3D 渲染容器 -->
    <canvas ref="canvas"></canvas>

    <!-- 提示信息 -->
    <div class="status-overlay" v-if="!isInitialized">
      <div class="loading-spinner"></div>
      <p>正在初始化 3D 场景...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as THREE from 'three'
import { useMachineStore } from '../stores/machineStore'

const canvas = ref(null)
const isInitialized = ref(false)

// 获取机车数据存储
const machineStore = useMachineStore()

// Three.js 对象
let scene, camera, renderer, locomotive

/**
 * 初始化 Three.js 场景
 */
const initScene = () => {
  console.log('[3D] 初始化 Three.js 场景')

  // 获取容器尺寸
  const container = canvas.value.parentElement
  const width = container.clientWidth
  const height = container.clientHeight

  // 创建场景
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0xf0f0f0)

  // 添加环境光
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
  scene.add(ambientLight)

  // 添加方向光
  const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8)
  directionalLight.position.set(5, 10, 7)
  directionalLight.castShadow = true
  scene.add(directionalLight)

  // 创建相机
  camera = new THREE.PerspectiveCamera(
    75,
    width / height,
    0.1,
    1000
  )
  camera.position.set(5, 4, 5)
  camera.lookAt(0, 0, 0)

  // 创建渲染器
  renderer = new THREE.WebGLRenderer({
    canvas: canvas.value,
    antialias: true,
    alpha: true
  })
  renderer.setSize(width, height)
  renderer.setPixelRatio(window.devicePixelRatio)
  renderer.shadowMap.enabled = true

  // 创建机车模型（长方体代表）
  createLocomotiveModel()

  // 添加地面网格
  addGridHelper()

  // 添加坐标轴（调试用）
  addAxesHelper()

  // 响应窗口大小变化
  window.addEventListener('resize', onWindowResize)

  // 启动动画循环
  animate()

  isInitialized.value = true
  console.log('[3D] 场景初始化完成')
}

/**
 * 创建机车 3D 模型
 * 使用长方体代表机车
 */
const createLocomotiveModel = () => {
  console.log('[3D] 创建机车模型')

  // 创建机车主体（长方体）
  const geometry = new THREE.BoxGeometry(4, 2, 1)
  const material = new THREE.MeshStandardMaterial({
    color: 0x4488ee,  // 初始蓝色
    roughness: 0.4,
    metalness: 0.6
  })

  locomotive = new THREE.Mesh(geometry, material)
  locomotive.castShadow = true
  locomotive.receiveShadow = true
  locomotive.position.y = 1

  scene.add(locomotive)

  // 添加机车的车轮（简化处理）
  addWheels()

  // 保存原始材料用于颜色更新
  locomotive.userData.originalColor = 0x4488ee
  locomotive.userData.originalMaterial = material
}

/**
 * 添加机车的车轮
 */
const addWheels = () => {
  const wheelGeometry = new THREE.CylinderGeometry(0.4, 0.4, 0.3, 32)
  const wheelMaterial = new THREE.MeshStandardMaterial({
    color: 0x222222,
    roughness: 0.8,
    metalness: 0.2
  })

  // 车轮位置
  const wheelPositions = [
    [-1.2, 0.4, 0.5],  // 左前轮
    [1.2, 0.4, 0.5],   // 右前轮
    [-1.2, 0.4, -0.5], // 左后轮
    [1.2, 0.4, -0.5]   // 右后轮
  ]

  wheelPositions.forEach(pos => {
    const wheel = new THREE.Mesh(wheelGeometry, wheelMaterial)
    wheel.rotation.z = Math.PI / 2
    wheel.position.set(...pos)
    wheel.castShadow = true
    locomotive.add(wheel)
  })
}

/**
 * 添加地面网格
 */
const addGridHelper = () => {
  const gridHelper = new THREE.GridHelper(20, 20, 0xcccccc, 0xeeeeee)
  gridHelper.position.y = 0
  scene.add(gridHelper)
}

/**
 * 添加坐标轴（调试用）
 */
const addAxesHelper = () => {
  const axesHelper = new THREE.AxesHelper(2)
  scene.add(axesHelper)
}

/**
 * 根据温度更新机车颜色
 */
const updateLocomotiveColor = (temperature) => {
  if (!locomotive) return

  let color

  // 根据温度判断颜色
  if (temperature > 60) {
    // 高温：红色
    color = 0xff4444
  } else if (temperature > 50) {
    // 中等温度：橙色
    color = 0xffaa00
  } else {
    // 正常：蓝色
    color = 0x4488ee
  }

  // 更新机车主体颜色
  locomotive.material.color.setHex(color)

  console.log(`[3D] 机车颜色已更新: ${color.toString(16)} (温度: ${temperature}°C)`)
}

/**
 * 监听传感器数据变化
 */
watch(() => machineStore.currentData, (newData) => {
  if (newData.temperature) {
    updateLocomotiveColor(newData.temperature)
  }
}, { deep: true })

/**
 * 动画循环
 */
const animate = () => {
  requestAnimationFrame(animate)

  // 机车轻微旋转动画（表示运行中）
  if (locomotive) {
    locomotive.rotation.y += 0.003
  }

  // 渲染场景
  renderer.render(scene, camera)
}

/**
 * 窗口大小变化回调
 */
const onWindowResize = () => {
  const container = canvas.value.parentElement
  const width = container.clientWidth
  const height = container.clientHeight

  camera.aspect = width / height
  camera.updateProjectionMatrix()
  renderer.setSize(width, height)

  console.log(`[3D] 窗口已调整: ${width}x${height}`)
}

/**
 * 生命周期：组件挂载
 */
onMounted(() => {
  console.log('[3D] 数字孪生组件已挂载')
  initScene()
})

/**
 * 生命周期：组件卸载
 */
onUnmounted(() => {
  console.log('[3D] 数字孪生组件正在卸载')

  // 清理资源
  window.removeEventListener('resize', onWindowResize)

  if (renderer) {
    renderer.dispose()
  }

  if (scene) {
    scene.traverse((object) => {
      if (object.geometry) object.geometry.dispose()
      if (object.material) {
        if (Array.isArray(object.material)) {
          object.material.forEach(mat => mat.dispose())
        } else {
          object.material.dispose()
        }
      }
    })
  }
})
</script>

<style scoped>
.digital-twin-container {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.status-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background: rgba(255, 255, 255, 0.9);
  z-index: 10;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.status-overlay p {
  color: #333;
  font-size: 16px;
  font-weight: 500;
}
</style>
