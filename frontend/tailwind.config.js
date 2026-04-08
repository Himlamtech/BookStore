/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        background: 'rgb(var(--color-background) / <alpha-value>)',
        surface: 'rgb(var(--color-surface) / <alpha-value>)',
        'surface-lowest': 'rgb(var(--color-surface-lowest) / <alpha-value>)',
        'surface-low': 'rgb(var(--color-surface-low) / <alpha-value>)',
        'surface-high': 'rgb(var(--color-surface-high) / <alpha-value>)',
        porcelain: 'rgb(var(--color-porcelain) / <alpha-value>)',
        ink: 'rgb(var(--color-ink) / <alpha-value>)',
        walnut: 'rgb(var(--color-walnut) / <alpha-value>)',
        amber: 'rgb(var(--color-amber) / <alpha-value>)',
        forest: 'rgb(var(--color-forest) / <alpha-value>)',
        outline: 'rgb(var(--color-outline) / <alpha-value>)',
        muted: 'rgb(var(--color-muted) / <alpha-value>)',
        success: 'rgb(var(--color-success) / <alpha-value>)',
        danger: 'rgb(var(--color-danger) / <alpha-value>)',
      },
      fontFamily: {
        headline: ['Noto Serif', 'serif'],
        body: ['Manrope', 'sans-serif'],
        label: ['Manrope', 'sans-serif'],
        mono: ['IBM Plex Mono', 'monospace'],
      },
      boxShadow: {
        ambient: '0 32px 64px -4px rgba(29, 27, 22, 0.06)',
        panel: '0 24px 48px -12px rgba(29, 27, 22, 0.12)',
      },
      borderRadius: {
        station: '1rem',
        pane: '1.25rem',
      },
      backgroundImage: {
        'walnut-glow':
          'linear-gradient(135deg, rgba(96, 51, 24, 1), rgba(124, 74, 45, 1))',
      },
    },
  },
  plugins: [],
}
