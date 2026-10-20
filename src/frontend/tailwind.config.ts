// Military HUD theme. `slate` and `indigo` are remapped (gunmetal navy + arc-reactor cyan) so every
// page picks up the look without per-page edits; `emerald` / `yellow` / `red` stay as status colors.
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: { DEFAULT: '#38e1ff', dark: '#0aa5c8' },
        slate: {
          50: '#f2f8fb', 100: '#e3eef5', 200: '#cfdfe9', 300: '#b4c8d6', 400: '#8aa4b8',
          500: '#5f7d96', 600: '#3b5670', 700: '#1e3247', 800: '#13202e', 900: '#0a1119', 950: '#05080d',
        },
        indigo: {
          50: '#effdff', 100: '#d4f8ff', 200: '#aef1ff', 300: '#7feaff', 400: '#38e1ff',
          500: '#00c8f0', 600: '#0aa5c8', 700: '#0b7f9c', 800: '#0c5c72', 900: '#0b3f4f', 950: '#062631',
        },
        arc: { DEFAULT: '#38e1ff', dim: '#0b7f9c', glow: '#7feaff' },
        hazard: '#ffb020',
        alert: '#ff3b3b',
        olive: '#9fb86a',
      },
      fontFamily: {
        hud: ['Rajdhani', 'Eurostile', 'Bank Gothic', 'ui-sans-serif', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      borderRadius: {
        none: '0', sm: '1px', DEFAULT: '2px', md: '2px', lg: '3px', xl: '4px', '2xl': '6px', full: '9999px',
      },
      keyframes: {
        scan: { '0%': { transform: 'translateY(-100%)' }, '100%': { transform: 'translateY(100vh)' } },
        blink: { '0%,49%': { opacity: '1' }, '50%,100%': { opacity: '0' } },
      },
      animation: {
        scan: 'scan 8s linear infinite',
        blink: 'blink 1s steps(1) infinite',
      },
    },
  },
}
