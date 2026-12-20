/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#080809',
        mist: '#F5F4F4',
      },
      fontFamily: {
        sans: ['Manrope', 'Segoe UI', 'sans-serif'],
        display: ['Syne', 'Manrope', 'sans-serif'],
      },
      boxShadow: {
        glow: '0 0 48px rgba(239, 68, 68, 0.3)',
      },
    },
  },
  plugins: [],
}
