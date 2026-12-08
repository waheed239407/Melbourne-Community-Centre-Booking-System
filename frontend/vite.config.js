import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const proxy = {
  '/api': {
    target: 'http://127.0.0.1:3001',
    changeOrigin: true,
    configure(server) {
      server.on('error', (_error, _req, res) => {
        if (res && typeof res.writeHead === 'function' && !res.headersSent) {
          res.writeHead(503, { 'Content-Type': 'application/json' })
          res.end(JSON.stringify({ error: 'Cannot reach the backend. Start npm start in the backend folder and check port 3001.' }))
        }
      })
    }
  }
}

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy }
})
