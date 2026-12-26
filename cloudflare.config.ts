import { defineConfig } from "cf/config";

export default defineConfig({
	worker: {
		name: "federicorossi-cv",
		compatibilityDate: "2026-12-25",
		domains: [
			"cv.federicorossi.com.ar",
		],
	},
});
