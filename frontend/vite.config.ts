/// <reference types="vitest/config" />
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, ".", "");
  const missionPort = Number(env.MISSION_CONTROL_PORT ?? "8790");
  if (!Number.isInteger(missionPort) || missionPort < 1 || missionPort > 65535) {
    throw new Error("MISSION_CONTROL_PORT must be a valid TCP port for the local API proxy");
  }
  const identityPort = Number(env.MISSION_CONTROL_IDENTITY_PORT ?? String(missionPort));
  if (!Number.isInteger(identityPort) || identityPort < 1 || identityPort > 65535) {
    throw new Error("MISSION_CONTROL_IDENTITY_PORT must be a valid TCP port for the chapter identity proxy");
  }
  return {
    plugins: [react()],
    server: {
      host: "127.0.0.1",
      port: 5173,
      strictPort: true,
      proxy: {
        "/api/publication/chapter-editor/distillation/03-chapter.md/source-identities": {
          target: `http://127.0.0.1:${identityPort}`,
          changeOrigin: false,
        },
        "/api": {
          target: `http://127.0.0.1:${missionPort}`,
          changeOrigin: false,
        },
      },
    },
    build: {
      outDir: "dist",
      sourcemap: false,
    },
    test: {
      environment: "jsdom",
      globals: true,
      setupFiles: "./src/test/setup.ts",
      css: false,
      restoreMocks: true,
    },
  };
});
