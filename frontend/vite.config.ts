import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Vite configuration for the CloudPilot AI frontend.
// Test-specific settings (jsdom, setup file) live in vitest.config.ts.
export default defineConfig({
  plugins: [react()],
});
