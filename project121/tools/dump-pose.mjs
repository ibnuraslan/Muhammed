// Prints keyframe coordinates for the given exercise IDs. Usage: node tools/dump-pose.mjs id [id...]
import { createServer } from 'vite';
const s = await createServer({ configFile: false, server: { middlewareMode: true }, logLevel: 'error' });
const m = await s.ssrLoadModule('/src/content/exercises/poses.ts');
const r = (p) => (p ? `${p.x.toFixed(1)},${p.y.toFixed(1)}` : '-');
for (const id of process.argv.slice(2)) {
  m.POSES[id].keyframes.forEach((k, i) =>
    console.warn(id, i, Object.entries(k).map(([n, p]) => `${n}=${r(p)}`).join(' ')),
  );
}
await s.close();
