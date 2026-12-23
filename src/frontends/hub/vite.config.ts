import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
	plugins: [react()],
	test: {
		environment: "jsdom",
		include: ["tests/**/*.test.{ts,tsx}"],
		// The catalog contract test is checked by the TypeScript compiler only.
		exclude: ["tests/catalog.test.ts", "node_modules/**"],
		passWithNoTests: true,
		setupFiles: ["tests/setup.ts"],
		css: false,
	},
});
