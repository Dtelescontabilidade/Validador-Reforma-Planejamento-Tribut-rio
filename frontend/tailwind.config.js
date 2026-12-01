/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        tinta: { DEFAULT: "#16202e", suave: "#4a5568" },
        base: { DEFAULT: "#f6f7f9", linha: "#e3e6eb" },
        marca: { DEFAULT: "#1f5f8b", escuro: "#174a6c", claro: "#e8f1f7" },
        alerta: "#b7791f",
        erro: "#c53030",
        ok: "#2f855a",
      },
      fontFamily: { sans: ["Inter", "system-ui", "sans-serif"] },
    },
  },
  plugins: [],
};
