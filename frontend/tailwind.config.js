/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        deep: "var(--surface-deep)",
        card: "var(--surface-card)",
        modal: "var(--surface-modal)",
        line: "var(--border-subtle)",
        safe: "var(--status-safe)",
        warn: "var(--status-warn)",
        danger: "var(--status-danger)",
        accent: "var(--accent-cyan)",
        ink: "var(--text-primary)",
        muted: "var(--text-muted)",
      },
    },
  },
};
