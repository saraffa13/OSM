const backend = "http://127.0.0.1:8000";
const proxy = {
  "/api/docs": { target: backend, rewrite: () => "/docs" },
  "/openapi.json": backend,
  "/api": backend,
};

export default {
  server: { proxy },
  preview: { proxy },
  build: {
    rollupOptions: {
      output: {
        manualChunks: { map: ["leaflet"], charts: ["recharts"] },
      },
    },
  },
};

