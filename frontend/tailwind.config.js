import frappeUIPreset, { content as frappeUIContent } from "frappe-ui/tailwind";

export default {
	presets: [frappeUIPreset],
	content: ["./index.html", "./src/**/*.{vue,js}", ...frappeUIContent],
	theme: {
		extend: {
			// From the OneCompliance logo sheet: Zoul Green, Deep Ink, Fresh Mint, Calm Tint
			colors: {
				brand: {
					DEFAULT: "#1b693f",
					ink: "#0f2a1e",
					mint: "#3fb57a",
					tint: "#e7f2ec",
				},
			},
			fontFamily: {
				brand: ['"Plus Jakarta Sans Variable"', "sans-serif"],
			},
		},
	},
};
