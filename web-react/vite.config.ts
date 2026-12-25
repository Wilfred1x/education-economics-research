import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Base path './' ensures static builds deploy cleanly on GitHub Pages under any repo name.
export default defineConfig({
  plugins: [react()],
  base: './',
  build: {
    outDir: 'dist',
    sourcemap: false,
  },
})
