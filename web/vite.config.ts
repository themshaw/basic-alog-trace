import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true, proxy: { '/api': 'http://127.0.0.1:4317' } },
  build: {
    chunkSizeWarningLimit: 4000,
    rollupOptions: {
      output: {
        manualChunks: (id) =>
          id.includes('/phaser/')
            ? 'phaser'
            : id.includes('/monaco-editor/') || id.includes('/@monaco-editor/')
              ? 'editor'
              : undefined,
      },
    },
  },
})
