import type { Config } from 'tailwindcss';

// Tailwind configuration. The dark theme is expressed with the default
// slate/blue/amber palettes instead of custom tokens, so no extra theme
// extension is required.
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {},
  },
  plugins: [],
} satisfies Config;
