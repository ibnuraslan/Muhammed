/// <reference types="vitest/config" />
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';

// Relative base ('./') lets the same build run at <user>.github.io/<repo>/,
// at a domain root, or under any sub-path, because routing uses the URL hash.
export default defineConfig({
  base: './',
  plugins: [
    react(),
    VitePWA({
      registerType: 'prompt',
      injectRegister: false,
      includeAssets: ['icons/*.png', 'icons/*.svg', 'offline.html'],
      manifest: {
        name: 'PROJECT 121',
        short_name: 'P121',
        description: 'Private, offline-first daily operating system for a 121-day programme.',
        start_url: './',
        scope: './',
        display: 'standalone',
        orientation: 'any',
        background_color: '#0b1118',
        theme_color: '#0b1118',
        icons: [
          { src: 'icons/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icons/icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icons/icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,png,svg,woff2,webmanifest}'],
        navigateFallback: 'index.html',
        cleanupOutdatedCaches: true,
        // The bundled language curriculum is one ~1.5 MB chunk; precache it so lessons work offline.
        maximumFileSizeToCacheInBytes: 4 * 1024 * 1024,
        // Nothing user-generated is ever fetched over the network, so no runtime caching rules.
        runtimeCaching: [],
      },
    }),
  ],
  build: {
    // Language content is intentionally a single lazily-loaded chunk.
    chunkSizeWarningLimit: 2000,
  },
  test: {
    environment: 'node',
    include: ['tests/**/*.test.ts', 'tests/**/*.test.tsx'],
  },
});
