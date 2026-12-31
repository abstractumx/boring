// Aurea: the Boring design system. Everything is cut on the golden ratio (φ ≈ 1.618).
//   colour   Ink & Brass: deep ink surfaces, ivory text, one brass accent. Values live in src/index.css.
//   space    Fibonacci steps: 3 · 5 · 8 · 13 · 21 · 34 · 55 · 89 · 144 · 233  (p-phi-4 = 13px …)
//   type     Ubuntu Sans (condensed caps for titles and labels) and Ubuntu Sans Mono;
//            √φ scale anchored on 13px: 13 · 16 · 21 · 27 · 34 · 55; nothing below 12px
//   layout   61.8 / 38.2 splits (grid-cols-golden) and golden rectangles (aspect-golden)
// `slate` and `indigo` stay as aliases of the neutral and brass ramps, so older pages share the look.
// `yellow` is an orange ramp: warnings must never read as the brass accent.
const v = (name: string) => `rgb(var(--${name}) / <alpha-value>)`

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        canvas: v('canvas'),
        surface: { DEFAULT: v('surface'), 2: v('surface-2'), 3: v('surface-3') },
        line: { DEFAULT: v('line'), strong: v('line-strong') },
        ink: { DEFAULT: v('ink'), 2: v('ink-2'), 3: v('ink-3') },
        brass: { DEFAULT: v('brass'), hi: v('brass-hi'), lo: v('brass-lo') },
        good: { DEFAULT: v('good'), ink: v('good-ink') },
        warn: v('warn'),
        bad: { DEFAULT: v('bad'), ink: v('bad-ink') },

        slate: {
          50: v('n-50'), 100: v('ink'), 200: v('n-200'), 300: v('n-300'), 400: v('ink-2'),
          500: v('n-500'), 600: v('ink-3'), 700: v('line-strong'), 800: v('line'), 900: v('surface'), 950: v('canvas'),
        },
        indigo: {
          50: '#faf5e8', 100: '#f3e8cf', 200: '#ebd8b0', 300: v('brass-hi'), 400: v('brass'),
          500: '#b08f52', 600: v('brass-lo'), 700: '#6e5830', 800: '#4d3e22', 900: '#322816', 950: '#1e180d',
        },
        yellow: {
          50: '#fff4ec', 100: '#fde6d7', 200: '#fbd0b6', 300: '#f6b48f', 400: '#f18a59',
          500: '#e0703c', 600: '#c0582a', 700: '#974321', 800: '#6f331c', 900: '#4c2416', 950: '#2b140c',
        },
        gold: { DEFAULT: v('brass'), light: v('brass-hi'), dim: v('brass-lo') },
        brand: { DEFAULT: v('brass'), dark: v('brass-lo') },
        arc: { DEFAULT: v('brass'), dim: v('brass-lo'), glow: v('brass-hi') },
        hazard: v('warn'),
        alert: v('bad'),
        olive: '#9fb86a',
      },
      fontFamily: {
        sans: ['"Ubuntu Sans"', 'Ubuntu', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        hud: ['"Ubuntu Sans"', 'Ubuntu', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        mono: ['"Ubuntu Sans Mono"', '"Ubuntu Mono"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      fontSize: {
        '2xs': ['12px', '16px'],
        xs: ['13px', '21px'],
        sm: ['14px', '22px'],
        base: ['16px', '26px'],
        lg: ['21px', '27px'],
        xl: ['27px', '34px'],
        '2xl': ['34px', '42px'],
        '3xl': ['55px', '60px'],
      },
      spacing: {
        'phi-1': '3px', 'phi-2': '5px', 'phi-3': '8px', 'phi-4': '13px', 'phi-5': '21px',
        'phi-6': '34px', 'phi-7': '55px', 'phi-8': '89px', 'phi-9': '144px', 'phi-10': '233px',
      },
      borderRadius: {
        none: '0', sm: '3px', DEFAULT: '5px', md: '5px', lg: '8px', xl: '13px', '2xl': '21px', full: '9999px',
      },
      aspectRatio: { golden: '1.618 / 1', 'golden-tall': '1 / 1.618' },
      gridTemplateColumns: {
        golden: 'minmax(0, 1.618fr) minmax(0, 1fr)',
        'golden-r': 'minmax(0, 1fr) minmax(0, 1.618fr)',
      },
    },
  },
}
