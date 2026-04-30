import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "var(--ink)",
        paper: "var(--paper)",
        surface: "var(--surface)",
        rule: "var(--rule)",
        mute: "var(--mute)",
        accent: "var(--accent)",
        "paper-deep": "var(--paper-deep)",
      },
      fontFamily: {
        serif: ["var(--font-plex-serif)", "Iowan Old Style", "Georgia", "serif"],
        sans: ["var(--font-plex-sans)", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["var(--font-plex-mono)", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      maxWidth: {
        prose: "720px",
        viz: "1040px",
        wide: "1280px",
      },
      letterSpacing: {
        eyebrow: "0.10em",
      },
      fontSize: {
        eyebrow: ["12px", { lineHeight: "1.3", letterSpacing: "0.10em" }],
        caption: ["14px", { lineHeight: "1.5" }],
        body: ["16px", { lineHeight: "1.65" }],
        "body-lg": ["19px", { lineHeight: "1.65" }],
        h3: ["22px", { lineHeight: "1.30" }],
        h2: ["28px", { lineHeight: "1.20" }],
        h1: ["36px", { lineHeight: "1.15" }],
        display: ["52px", { lineHeight: "1.05" }],
      },
    },
  },
  plugins: [],
};

export default config;
