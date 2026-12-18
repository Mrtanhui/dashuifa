import { defineConfig } from 'vite'
export default defineConfig({
  base: './',
  publicDir: '../.build/public',
  build: {
    target: 'es2022',
    modulePreload: false,
    chunkSizeWarningLimit: 1000,
    rolldownOptions: {output: {codeSplitting: false}},
  },
})
