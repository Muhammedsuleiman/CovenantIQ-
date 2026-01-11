import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: 'localhost',
    port: 5173,
    open: false, // Don't auto-open browser
    strictPort: false, // Allow fallback to next port if 5173 is taken
  },
})
