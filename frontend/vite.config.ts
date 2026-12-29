import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig(({ command, mode }) => {
  // Without this, a deployed site would have no backend address
  if (
    command === "build" &&
    !loadEnv(mode, process.cwd(), "VITE_").VITE_API_URL
  ) {
    throw new Error("VITE_API_URL is missing. Set it before building.");
  }

  return {
    plugins: [
      react(),
      tailwindcss(),
    ],
  };
});
