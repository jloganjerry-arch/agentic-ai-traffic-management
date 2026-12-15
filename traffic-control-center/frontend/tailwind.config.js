/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        its: {
          bg: '#11161D',
          card: '#171E28',
          elevated: '#1E2734',
          border: '#273242',
          borderHover: '#35445A',
          blue: '#3B82F6',
          blueHover: '#2563EB',
          cyan: '#38BDF8',
          green: '#22C55E',
          amber: '#F59E0B',
          red: '#EF4444',
          text: '#F3F4F6',
          subtext: '#9CA3AF',
          muted: '#6B7280',
        },
      },
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'Monaco', 'monospace'],
      },
    },
  },
  plugins: [],
};
