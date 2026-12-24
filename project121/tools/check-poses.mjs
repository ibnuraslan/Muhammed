// Prints IK warnings from building poses. Usage: node tools/check-poses.mjs
import { createServer } from 'vite';
const s = await createServer({ configFile: false, server: { middlewareMode: true }, logLevel: 'error' });
const m = await s.ssrLoadModule('/src/content/exercises/poses.ts');
console.warn(Object.keys(m.POSES).length, 'poses');
for (const w of m.POSE_BUILD_WARNINGS) console.warn(w);
await s.close();
