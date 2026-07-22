/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{js,ts,jsx,tsx,mdx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        krishna: {
          50: '#F1F7F3', 100: '#DDECE2', 200: '#BBD6C7', 300: '#90BAA4',
          400: '#649A7D', 500: '#427A5B', 600: '#2E5F43', 700: '#244934',
          800: '#1F3A2B', 900: '#1C3125', 950: '#0E1A14',
        },
        terracotta: {
          50: '#FDF6F3', 100: '#FBE8E0', 200: '#F3CBB8', 300: '#E9A689',
          400: '#DD7852', 500: '#C85A32', 600: '#9C4221', 700: '#7E3319',
          800: '#682C17', 900: '#562615', 950: '#2E1108',
        },
        marigold: {
          50: '#FFF9EB', 100: '#FFF0C6', 200: '#FFE088', 300: '#FFCD4A',
          400: '#FFB81B', 500: '#FCA311', 600: '#DE8300', 700: '#B86203',
          800: '#944D0A', 900: '#7A3F0C', 950: '#452003',
        },
        sand: {
          50: '#FDFBF8', 100: '#F4F1EA', 200: '#E8E1D3', 300: '#D9CDB8',
          400: '#C4B298', 500: '#AFA38A', 600: '#988D77', 700: '#7C7362',
          800: '#625A4D', 900: '#4D473E', 950: '#2E2A24',
        }
      },
      fontFamily: {
        sans: ['var(--font-dmsans)', 'system-ui', 'sans-serif'],
        display: ['var(--font-fraunces)', 'serif'],
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease-out forwards',
        'slide-up': 'slideUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards',
        'slide-in-right': 'slideInRight 0.3s ease-out',
        'pulse-soft': 'pulseSoft 2s ease-in-out infinite',
        'bounce-gentle': 'bounceGentle 1s ease-in-out infinite',
        'blob': 'blob 10s infinite',
      },
      keyframes: {
        fadeIn: { '0%': { opacity: '0' }, '100%': { opacity: '1' } },
        slideUp: { '0%': { opacity: '0', transform: 'translateY(20px)' }, '100%': { opacity: '1', transform: 'translateY(0)' } },
        slideInRight: { '0%': { opacity: '0', transform: 'translateX(20px)' }, '100%': { opacity: '1', transform: 'translateX(0)' } },
        pulseSoft: { '0%, 100%': { opacity: '1' }, '50%': { opacity: '0.7' } },
        bounceGentle: { '0%, 100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-5px)' } },
        blob: {
          '0%': { transform: 'translate(0px, 0px) scale(1)' },
          '33%': { transform: 'translate(30px, -50px) scale(1.1)' },
          '66%': { transform: 'translate(-20px, 20px) scale(0.9)' },
          '100%': { transform: 'translate(0px, 0px) scale(1)' },
        }
      },
      boxShadow: {
        'soft': '0 20px 40px -15px rgba(0, 0, 0, 0.05)',
        'soft-dark': '0 20px 40px -15px rgba(0, 0, 0, 0.3)',
      }
    },
  },
  plugins: [],
};
