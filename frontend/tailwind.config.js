/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#090A0F",
        surface: "#12141E",
        surfaceElevated: "#181B28",
        ink: "#F7F8FC",
        muted: "#9599AD",
        success: "#10B981",
        danger: "#F43F5E",
        royal: {
          DEFAULT: "#2563EB",
          400: "#60A5FA",
          500: "#2F6BFF",
          600: "#1D4ED8",
          700: "#1E3A8A",
          900: "#0F1E5C",
        },
        lavender: {
          DEFAULT: "#8B5CF6",
          100: "#211B38",
          200: "#312754",
          500: "#8B5CF6",
          600: "#7C3AED",
        },
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        body: ["Plus Jakarta Sans", "sans-serif"],
      },
      borderRadius: {
        "4xl": "2rem",
      },
      boxShadow: {
        card: "0 20px 45px -24px rgba(0, 0, 0, 0.75)",
        glow: "0 0 0 1px rgba(47, 107, 255, 0.45), 0 18px 40px -18px rgba(37, 99, 235, 0.45)",
      },
    },
  },
  plugins: [],
};
