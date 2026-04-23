import { defineConfig } from "vite"
import react from "@vitejs/plugin-react"
import tailwindcss from "@tailwindcss/vite"
import path from "path"
import { compression, defineAlgorithm } from "vite-plugin-compression2"

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
    compression({
      algorithms: [
        defineAlgorithm("gzip", { level: 6 }),
        defineAlgorithm("brotliCompress", {
          params: {
            [1]: 6,
          },
        }),
      ],
      threshold: 10240,
    }),
  ],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("node_modules")) {
            if (id.includes("react") || id.includes("react-dom")) {
              return "vendor"
            }
            if (id.includes("antd")) {
              return "antd"
            }
            if (id.includes("axios") || id.includes("dayjs") || id.includes("zustand")) {
              return "utils"
            }
          }
        },
      },
    },
  },
})
