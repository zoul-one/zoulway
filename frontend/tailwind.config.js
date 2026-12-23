import frappeUIPreset, { content as frappeUIContent } from "frappe-ui/tailwind";

export default {
	presets: [frappeUIPreset],
	content: ["./index.html", "./src/**/*.{vue,js}", ...frappeUIContent],
	theme: {
		extend: {
			// Taken from the One Compliance brochure
			colors: {
				brand: {
					DEFAULT: "#174c45",
					dark: "#0f3d33",
					accent: "#2f9e7a",
					tint: "#f0f7f4",
				},
			},
		},
	},
};
