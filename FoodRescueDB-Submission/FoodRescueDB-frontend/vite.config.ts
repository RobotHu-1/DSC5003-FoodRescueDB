import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// The backend already allows CORS from localhost:5173 by default, so a proxy
// is optional. We read the API base URL from VITE_API_BASE_URL in the app.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Uncomment if you prefer to call the API same-origin via a proxy:
    // proxy: {
    //   '/api': {
    //     target: 'http://127.0.0.1:8000',
    //     changeOrigin: true,
    //     rewrite: (path) => path.replace(/^\/api/, ''),
    //   },
    // },
  },
});
