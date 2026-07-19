/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        fifa: {
          blue: "#0033cc",
          purple: "#6600cc",
          neonCyan: "#00ffff",
          neonGreen: "#39ff14",
          neonMagenta: "#ff007f",
          darkBg: "#060913",
          cardBg: "rgba(10, 16, 32, 0.6)",
          border: "rgba(0, 255, 255, 0.15)"
        }
      },
      backgroundImage: {
        "gradient-radial": "radial-gradient(var(--tw-gradient-stops))",
        "gradient-conic": "conic-gradient(from 180deg at 50% 50%, var(--tw-gradient-stops))",
        "neon-gradient": "linear-gradient(135deg, #0033cc 0%, #6600cc 50%, #ff007f 100%)",
        "glass-gradient": "linear-gradient(135deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.01) 100%)"
      },
      boxShadow: {
        "neon-glow": "0 0 15px rgba(0, 255, 255, 0.4)",
        "neon-glow-purple": "0 0 15px rgba(102, 0, 204, 0.4)",
        "glass-shadow": "0 8px 32px 0 rgba(0, 0, 0, 0.37)"
      },
      backdropBlur: {
        xs: "2px"
      }
    },
  },
  plugins: [],
}
