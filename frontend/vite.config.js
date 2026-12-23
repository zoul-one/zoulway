import path from "path";
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import frappeui from "frappe-ui/vite";

export default defineConfig({
	plugins: [
		frappeui({
			frappeProxy: true,
			jinjaBootData: true,
			buildConfig: {
				outDir: path.resolve(import.meta.dirname, "../zoulway/public/frontend"),
				baseUrl: "/assets/zoulway/frontend/",
				indexHtmlPath: path.resolve(
					import.meta.dirname,
					"../zoulway/www/one-compliance.html"
				),
			},
		}),
		vue(),
	],
	optimizeDeps: {
		// frappe-ui ships source files, so Vite must not pre-bundle it
		exclude: ["frappe-ui"],
	},
});
