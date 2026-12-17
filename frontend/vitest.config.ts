import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

// Vitest configuration. Kept separate from vite.config.ts so the production
// build configuration stays free of test-only settings.
export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.ts',
  },
});
