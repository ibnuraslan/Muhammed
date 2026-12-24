/* Dev-only harness: renders contact sheets and a live player for visual checks. */
import { createRoot } from 'react-dom/client';
import ExerciseFigure, { FigureFrame, interpolatePose } from '../../src/components/ExerciseFigure';
import { POSES } from '../../src/content/exercises/poses';

const q = new URLSearchParams(location.search);
const mode = q.get('mode') ?? 'sheet';
const ids = (q.get('ids') ?? '').split(',').filter(Boolean);
const showMid = q.get('mid') === '1';
if (q.get('theme') === 'light') document.body.classList.add('light');
if (q.get('cols')) document.body.style.setProperty('--cols', q.get('cols'));

function Sheet() {
  const list = ids.length ? ids : Object.keys(POSES);
  return (
    <div className="grid">
      {list.map((id) => {
        const a = POSES[id];
        if (!a) return <div key={id}>missing {id}</div>;
        const frames = a.keyframes.flatMap((k, i) => {
          const out = [{ pose: k, cap: `k${i}` }];
          if (showMid && i < a.keyframes.length - 1) out.push({ pose: interpolatePose(k, a.keyframes[i + 1], 0.5), cap: `k${i}.5` });
          return out;
        });
        return (
          <div className="card" key={id}>
            <h3>
              {id} <small>({a.view}, {a.loop}, {a.cycleSec}s)</small>
            </h3>
            <div className="frames">
              {frames.map((fr, i) => (
                <div key={i}>
                  <FigureFrame anim={a} pose={fr.pose} label={id} />
                  <div className="cap">{fr.cap}</div>
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}

function Live() {
  const id = ids[0] ?? 'pushup';
  return (
    <div>
      <div className="live" id="live-anim">
        <ExerciseFigure exerciseId={id} />
      </div>
      <div className="live" id="live-stills">
        <ExerciseFigure exerciseId={id} reducedMotion />
      </div>
      <div className="live" id="live-compact" style={{ width: 90 }}>
        <ExerciseFigure exerciseId={id} compact />
      </div>
      <div className="live" id="live-missing">
        <ExerciseFigure exerciseId="does-not-exist" />
      </div>
    </div>
  );
}

createRoot(document.getElementById('root')!).render(mode === 'live' ? <Live /> : <Sheet />);
