import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')

  return {
    plugins: [vue(), tailwindcss()],
    // Permite um segundo servidor (ambiente de teste) com cache próprio
    cacheDir: env.VITE_CACHE_DIR || 'node_modules/.vite',
    server: {
      // Em dev o front chama /api no próprio Vite, que repassa para o backend.
      // Assim não há CORS e o celular na mesma rede só precisa enxergar o Vite.
      proxy: {
        '/api': {
          target: env.API_PROXY_TARGET || 'http://localhost:8000',
          changeOrigin: true,
        },
      },
    },
  }
})
