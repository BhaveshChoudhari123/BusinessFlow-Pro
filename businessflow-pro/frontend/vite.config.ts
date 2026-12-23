import { defineConfig } from "vitest/config";
import tailwind from "@tailwindcss/vite";
export default defineConfig({
  plugins: [tailwind()],
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/health": "http://127.0.0.1:8000",
    },
  },
  test: { include: ["src/**/*.test.tsx"], environment: "jsdom" },
  build: { chunkSizeWarningLimit: 800 },
});
