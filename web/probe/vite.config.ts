import { defineConfig } from 'vite'

// Only the isolated smoke-test export may be copied to the local preview.
export default defineConfig({
  publicDir: '../../.build/sample',
  build: {
    outDir: '../../.build/probe-dist',
    emptyOutDir: true,
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [{ name: 'three-core', test: /three[\/]build[\/]three\.core/ }],
        },
      },
    },
  },
})
