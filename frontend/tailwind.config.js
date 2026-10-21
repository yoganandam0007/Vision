/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        google: {
          bg: '#F8F9FA',
          surface: '#FFFFFF',
          text: '#202124',
          subtext: '#5F6368',
          blue: '#1A73E8',
          blueHover: '#1765CC',
          blueSubtle: '#E8F0FE',
          green: '#188038',
          yellow: '#B06000',
          red: '#D93025',
          border: '#DADCE0',
        },
        dark: {
          bg: '#131314',
          surface: '#1E1F20',
          elevated: '#282A2C',
          text: '#E8EAED',
          subtext: '#9AA0A6',
          blue: '#8AB4F8',
          blueSubtle: '#26364A',
          border: '#3C4043',
        }
      },
      fontFamily: {
        sans: ['Inter', 'Google Sans', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      }
    },
  },
  plugins: [],
}
