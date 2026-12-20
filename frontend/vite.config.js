import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Local dev: React on 5173, Django on 8000. The proxy forwards
// /api calls to Django, so the frontend code can always use
// same-origin "/api" — exactly like production, where Django
// serves the built React app itself.
const proxy = {
  '/api': 'http://127.0.0.1:8000',
}

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
})
