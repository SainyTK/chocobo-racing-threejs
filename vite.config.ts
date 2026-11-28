import { defineConfig, type Plugin } from 'vite';

/** Where the page finds the signaling Worker: production for builds, the local Wrangler for development. */
const PRODUCTION_SIGNAL_URL = 'https://cbr-signal.sainytk.com';
const DEVELOPMENT_SIGNAL_URL = 'http://localhost:8787';
const CLOUDFLARE_BEACON_URL = 'https://static.cloudflareinsights.com/beacon.min.js';
const CLOUDFLARE_ANALYTICS_TOKEN = 'acbdacfed91145119f09daae835a17fe';

const cloudflareAnalytics = (): Plugin => ({
  name: 'cloudflare-analytics',
  apply: 'build',
  transformIndexHtml: () => [{ tag: 'script', attrs: { defer: true, src: CLOUDFLARE_BEACON_URL, 'data-cf-beacon': JSON.stringify({ token: CLOUDFLARE_ANALYTICS_TOKEN, spa: true }) }, injectTo: 'body' }],
});

export default defineConfig(({ command }) => ({
  plugins: [cloudflareAnalytics()],
  define: { 'import.meta.env.VITE_SIGNAL_URL': JSON.stringify(process.env.VITE_SIGNAL_URL || (command === 'build' ? PRODUCTION_SIGNAL_URL : DEVELOPMENT_SIGNAL_URL)) },
  server: { watch: { ignored: ['**/output/**', '**/tests/**', '**/docs/**'] } },
  // `npm run tunnel` serves the build through a Cloudflare quick tunnel.
  preview: { allowedHosts: ['.trycloudflare.com'] },
  build: { rollupOptions: { output: { manualChunks: { three: ['three'], loaders: ['three/addons/loaders/GLTFLoader.js', 'three/addons/libs/meshopt_decoder.module.js', 'three/addons/utils/SkeletonUtils.js'] } } } },
}));
