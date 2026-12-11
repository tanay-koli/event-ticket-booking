/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#F6F5FA",
        surface: "#FFFFFF",
        ink: "#15141A",
        muted: "#6B6878",
        success: "#2E9E6B",
        danger: "#D64550",
        lavender: {
          DEFAULT: "#8E83D8",
          100: "#EDEAF9",
          200: "#D9D3F2",
          500: "#8E83D8",
          600: "#7A6FCC",
        },
      },
      fontFamily: {
        display: ["Fraunces", "serif"],
        body: ["DM Sans", "sans-serif"],
      },
      borderRadius: {
        "4xl": "2.5rem",
      },
      boxShadow: {
        card: "0 18px 40px -20px rgba(21, 20, 26, 0.25)",
      },
    },
  },
  plugins: [],
};
