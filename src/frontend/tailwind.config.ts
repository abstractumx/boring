// Command theme: black + gold, high contrast, readable type.
// `slate` is remapped to warm neutral blacks/greys and `indigo` to gold, so every page picks up the
// look without per-page edits. `yellow` is remapped to orange so warnings never read as the gold accent.
// Status colors: emerald = ok, yellow (orange) / hazard = warning, red = critical. Gold = accent / selection.
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        slate: {
          50: '#fafaf9', 100: '#f4f3f1', 200: '#e6e4e0', 300: '#d3d0cb', 400: '#b4afa8',
          500: '#9b958d', 600: '#827c74', 700: '#3b3834', 800: '#262421', 900: '#161513', 950: '#0a0a09',
        },
        indigo: {
          50: '#fbf7ea', 100: '#f6ecc8', 200: '#eedb94', 300: '#e5c766', 400: '#d4af37',
          500: '#b8962b', 600: '#977a22', 700: '#75601c', 800: '#554516', 900: '#3a3011', 950: '#221c0a',
        },
        yellow: {
          50: '#fff7ed', 100: '#ffedd5', 200: '#fed7aa', 300: '#fdba74', 400: '#fb923c',
          500: '#f97316', 600: '#ea580c', 700: '#c2410c', 800: '#9a3412', 900: '#7c2d12', 950: '#431407',
        },
        gold: { DEFAULT: '#d4af37', light: '#e5c766', dim: '#75601c' },
        brand: { DEFAULT: '#d4af37', dark: '#977a22' },
        arc: { DEFAULT: '#d4af37', dim: '#75601c', glow: '#e5c766' },
        hazard: '#fb923c',
        alert: '#ef4444',
        olive: '#9fb86a',
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        hud: ['"IBM Plex Sans Condensed"', '"IBM Plex Sans"', 'ui-sans-serif', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      // Readable scale: nothing below 12px.
      fontSize: {
        '2xs': ['12px', '16px'],
        xs: ['13px', '18px'],
        sm: ['14px', '20px'],
        base: ['15px', '22px'],
        lg: ['17px', '24px'],
        xl: ['19px', '26px'],
        '2xl': ['24px', '30px'],
        '3xl': ['30px', '36px'],
      },
      borderRadius: {
        none: '0', sm: '1px', DEFAULT: '2px', md: '2px', lg: '3px', xl: '4px', '2xl': '6px', full: '9999px',
      },
    },
  },
}
