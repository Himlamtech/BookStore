import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

const proxyRule = (
  target: string,
  rewrite: (path: string) => string,
) => ({
  target,
  changeOrigin: true,
  rewrite,
})

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', '')

  return {
    plugins: [react()],
    server: {
      host: '0.0.0.0',
      port: 8000,
      proxy: {
        '/api': proxyRule(
          env.VITE_PROXY_API_TARGET || 'http://localhost:8013',
          (path) => path.replace(/^\/api/, ''),
        ),
      },
    },
  }
})
