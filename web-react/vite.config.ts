import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Base path './' ensures static builds deploy cleanly on GitHub Pages under any repo name.
export default defineConfig({
  plugins: [react()],
  base: './',
  build: {
    outDir: 'dist',
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('node_modules')) return
          if (
            id.includes('d3-geo') ||
            id.includes('topojson-client') ||
            id.includes('topojson-specification') ||
            id.includes('us-atlas')
          ) {
            return 'map'
          }
          if (id.includes('recharts') || id.includes('/d3-') || id.includes('victory-vendor')) {
            return 'charts'
          }
          if (id.includes('lucide-react')) return 'icons'
          if (id.includes('react-dom') || id.includes('/react/') || id.includes('scheduler')) {
            return 'react'
          }
          return 'vendor'
        },
      },
    },
  },
})
