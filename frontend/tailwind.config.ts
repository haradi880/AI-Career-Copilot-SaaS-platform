import type { Config } from "tailwindcss";

export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#111827",
        cloud: "#f8fafc",
        brand: {
          50: "#eef8ff",
          500: "#0ea5e9",
          700: "#0369a1"
        },
        mint: "#22c55e",
        coral: "#f97316"
      },
      boxShadow: {
        glass: "0 24px 80px rgba(15, 23, 42, 0.16)"
      }
    }
  },
  plugins: []
} satisfies Config;

