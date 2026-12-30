import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [
    react(),
    {
      name: 'offline-hold',
      configureServer() {
        throw new Error('Development server suspended. Build and preview the offline page.')
      },
    },
  ],
  preview: {
    host: '127.0.0.1',
    cors: false,
    headers: { 'Cache-Control': 'no-store' },
  },
})
