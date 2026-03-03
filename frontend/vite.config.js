import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

/**
 * Vite 构建配置
 */
export default defineConfig({
  plugins: [vue()],
  server: {
    // 开发服务器端口
    port: 5173,
    // 热模块替换
    hmr: true,
  },
  build: {
    // 构建输出目录
    outDir: 'dist',
    // 是否生成 source map
    sourcemap: false,
  }
})
