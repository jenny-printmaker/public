import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  optimizeDeps: {
    // Viteにこのパッケージを強制的に事前バンドルさせる
    exclude: ['@unhead/vue']
  },
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  // 開発環境の設定
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      // 開発環境でのAPIリクエストをバックエンドにプロキシ
      '/api': {
        target: 'http://backend:8000', // docker-compose環境用
        changeOrigin: true,
        secure: false,
      }
    }
  },
  // 本番環境（Static Site）の設定
  // Static Siteでは public/_redirects ファイルでAPIリクエストを転送
  // ビルド時の環境変数（VITE_*）は自動的に読み込まれます
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    // ソースマップの生成（本番環境ではfalse推奨）
    sourcemap: false,
  }
})
