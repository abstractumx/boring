import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The Founder API (.claude/orchestrator/founder_dashboard_server.py) listens on BORING_API_PORT (default 8765).
const apiPort = process.env.BORING_API_PORT ?? '8765'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { '/api': `http://127.0.0.1:${apiPort}` }
  }
})
