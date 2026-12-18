import { defineConfig } from "@playwright/test";
const baseURL = process.env.JAUNT_URL || "http://127.0.0.1:5173";
export default defineConfig({
  testDir: "tests",
  outputDir: "node_modules/.test-results",
  use: { channel: "chrome", baseURL },
  webServer: process.env.JAUNT_URL ? undefined : {
    command: "npm run dev -- --host 127.0.0.1",
    url: baseURL,
    reuseExistingServer: true,
  },
});
