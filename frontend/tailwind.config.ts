import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50:  "#fdf4ff",
          100: "#fae8ff",
          200: "#f3d4fe",
          300: "#e9b8fd",
          400: "#d978fb",
          500: "#c849f4",
          600: "#ae29d9",
          700: "#9220b3",
          800: "#791e92",
          900: "#651c78",
          950: "#430655",
        },
      },
      boxShadow: {
        "glow-sm":    "0 0 12px 2px rgba(200,73,244,0.18)",
        "glow-md":    "0 0 24px 4px rgba(200,73,244,0.22)",
        "card":       "0 2px 8px 0 rgba(174,41,217,0.06), 0 1px 3px 0 rgba(0,0,0,0.06)",
        "card-hover": "0 8px 24px 0 rgba(174,41,217,0.12), 0 2px 6px 0 rgba(0,0,0,0.08)",
      },
      animation: {
        "fade-in": "fadeIn 0.3s ease-in-out",
        "slide-up": "slideUp 0.4s ease-out",
        "pulse-slow": "pulse 3s infinite",
        typing: "typing 1.2s steps(3) infinite",
        "float":   "float 6s ease-in-out infinite",
        "shimmer": "shimmer 2s linear infinite",
      },
      keyframes: {
        fadeIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
        slideUp: {
          "0%": { transform: "translateY(20px)", opacity: "0" },
          "100%": { transform: "translateY(0)", opacity: "1" },
        },
        typing: {
          "0%, 100%": { content: "''" },
          "33%": { content: "'.'" },
          "66%": { content: "'..'" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%":      { transform: "translateY(-8px)" },
        },
        shimmer: {
          "0%":   { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
