// The landing page is rendered at build time (fast first paint, readable without JS);
// the rest of the app stays a single-page app.
export const ssr = true;
export const prerender = true;
