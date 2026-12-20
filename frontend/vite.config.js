import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Mọi request /api được chuyển sang backend FastAPI (cổng 8000) => không bị lỗi CORS khi dev
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": "http://localhost:8000" } },
});
