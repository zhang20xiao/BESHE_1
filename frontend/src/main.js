/**
 * 应用程序入口点
 * 初始化 Vue 应用和全局配置
 */

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'

// 创建 Vue 应用实例
const app = createApp(App)

// 使用 Pinia 状态管理
app.use(createPinia())

// 挂载应用到 DOM
app.mount('#app')
