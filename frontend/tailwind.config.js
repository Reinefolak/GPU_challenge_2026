/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        trust: {
          dark: '#0B1220',
          primary: '#2563EB',
          cyan: '#06B6D4',
          success: '#10B981',
          danger: '#EF4444',
          bg: '#F8FAFC',
          text: '#172033',
          card: '#131D31',
          border: '#1E293B',
          muted: '#64748B'
        }
      }
    },
  },
  plugins: [],
}
