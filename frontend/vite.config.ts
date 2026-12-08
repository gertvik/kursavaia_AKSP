import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// при локальной разработке запросы /api проксируются на шлюз
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://localhost:8080" } },
});
