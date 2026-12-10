import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vitest/config';

export default defineConfig({
	plugins: [
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},
			// SPA: every route falls back to 200.html, which FastAPI serves for unknown paths.
			adapter: adapter({ fallback: '200.html', strict: true }),
			// Prerendered pages (the landing) get their CSS inline: no render-blocking requests.
			inlineStyleThreshold: 64 * 1024
		})
	],
	build: {
		// Never turn small fonts into data: URLs (the CSP only allows fonts from our origin).
		assetsInlineLimit: 0
	},
	server: {
		port: 5173,
		strictPort: true,
		// Same-origin in development: the browser only ever talks to :5173.
		proxy: {
			'/api': { target: 'http://127.0.0.1:8000', changeOrigin: false }
		}
	},
	test: {
		include: ['src/**/*.test.ts'],
		environment: 'node'
	}
});
