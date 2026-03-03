/**
 * 机车数据 Pinia 存储
 * 管理应用程序的全局状态
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useMachineStore = defineStore('machine', () => {
  // 状态定义

  // WebSocket 连接实例
  let websocket = null

  // 连接状态标志
  const isConnected = ref(false)

  // 当前数据
  const currentData = ref({
    machineId: 'LOCOMOTIVE-001',
    voltage: 0,
    vibration: 0,
    temperature: 0,
    timestamp: '',
  })

  // 数据历史（最多保存 100 条）
  const dataHistory = ref([])

  // 最大历史记录数
  const MAX_HISTORY = 100

  /**
   * 初始化 WebSocket 连接
   */
  const initWebSocket = () => {
    console.log('[WebSocket] 正在连接到服务器...')

    try {
      // 创建 WebSocket 连接
      // 使用 STOMP 协议与 Spring Boot WebSocket 通信
      websocket = new WebSocket('ws://localhost:8080/api/ws/machine-data')

      // 连接打开事件
      websocket.onopen = () => {
        console.log('[WebSocket] ✓ 连接已建立')
        isConnected.value = true

        // 订阅服务器端的消息主题
        if (websocket.readyState === WebSocket.OPEN) {
          // 发送 STOMP 连接帧
          const connectFrame = `CONNECT
accept-version:1.0,1.1,1.2
heart-beat:0,0

\0`
          websocket.send(connectFrame)

          // 订阅机车数据主题
          const subscribeFrame = `SUBSCRIBE
id:sub-1
destination:/topic/machine-data

\0`
          websocket.send(subscribeFrame)
        }
      }

      // 接收消息事件
      websocket.onmessage = (event) => {
        handleWebSocketMessage(event.data)
      }

      // 连接关闭事件
      websocket.onclose = () => {
        console.log('[WebSocket] 连接已关闭')
        isConnected.value = false

        // 尝试重新连接
        setTimeout(() => {
          console.log('[WebSocket] 尝试重新连接...')
          initWebSocket()
        }, 3000)
      }

      // 连接错误事件
      websocket.onerror = (error) => {
        console.error('[WebSocket] 连接错误:', error)
        isConnected.value = false
      }

    } catch (error) {
      console.error('[WebSocket] 初始化失败:', error)
      isConnected.value = false
    }
  }

  /**
   * 处理 WebSocket 消息
   */
  const handleWebSocketMessage = (message) => {
    try {
      // STOMP 消息格式处理
      if (message.includes('MESSAGE')) {
        // 提取 JSON 数据（STOMP 帧格式）
        const lines = message.split('\n')
        let jsonStr = ''
        let inBody = false

        for (let line of lines) {
          if (inBody) {
            jsonStr += line + '\n'
          }
          if (line === '') {
            inBody = true
          }
        }

        jsonStr = jsonStr.trim().replace(/\0/g, '')

        if (jsonStr) {
          const data = JSON.parse(jsonStr)
          updateSensorData(data)
        }
      } else if (message.startsWith('{')) {
        // 直接 JSON 消息处理
        const data = JSON.parse(message)
        updateSensorData(data)
      }
    } catch (error) {
      console.error('[WebSocket] 消息处理错误:', error)
    }
  }

  /**
   * 更新传感器数据
   */
  const updateSensorData = (data) => {
    // 更新当前数据
    currentData.value = {
      machineId: data.machine_id || data.machineId || 'LOCOMOTIVE-001',
      voltage: parseFloat(data.voltage || 0),
      vibration: parseFloat(data.vibration || 0),
      temperature: parseFloat(data.temperature || 0),
      timestamp: data.timestamp || new Date().toISOString(),
      status: data.status || 'normal',
    }

    // 添加到历史记录
    dataHistory.value.push(currentData.value)

    // 限制历史记录数量
    if (dataHistory.value.length > MAX_HISTORY) {
      dataHistory.value.shift()
    }

    console.log(
      `[数据更新] 温度: ${currentData.value.temperature}°C | ` +
      `电压: ${currentData.value.voltage}V | ` +
      `振动: ${currentData.value.vibration}mm/s`
    )
  }

  /**
   * 关闭 WebSocket 连接
   */
  const closeWebSocket = () => {
    if (websocket) {
      console.log('[WebSocket] 正在关闭连接...')
      websocket.close()
      isConnected.value = false
    }
  }

  /**
   * 发送消息到服务器
   */
  const sendMessage = (message) => {
    if (websocket && websocket.readyState === WebSocket.OPEN) {
      websocket.send(JSON.stringify(message))
      console.log('[WebSocket] 消息已发送:', message)
    } else {
      console.error('[WebSocket] 连接未建立，无法发送消息')
    }
  }

  /**
   * 获取温度警告级别
   */
  const getTempLevel = computed(() => {
    const temp = currentData.value.temperature
    if (temp > 60) return 'critical'
    if (temp > 50) return 'warning'
    return 'normal'
  })

  /**
   * 获取振动警告级别
   */
  const getVibrationLevel = computed(() => {
    const vib = currentData.value.vibration
    if (vib > 80) return 'critical'
    if (vib > 50) return 'warning'
    return 'normal'
  })

  return {
    // 状态
    isConnected,
    currentData,
    dataHistory,

    // 计算属性
    getTempLevel,
    getVibrationLevel,

    // 方法
    initWebSocket,
    closeWebSocket,
    sendMessage,
    updateSensorData,
  }
})
