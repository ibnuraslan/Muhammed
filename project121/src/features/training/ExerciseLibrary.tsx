import { useState } from 'react';
import { EXERCISES } from '../../app/content';
import ExerciseFigure from '../../components/ExerciseFigure';
import { BackLink, Icon } from '../../components/ui';
import type { ExerciseCategory } from '../../content/types';

const CATS: { id: ExerciseCategory | 'all'; label: string }[] = [
  { id: 'all', label: 'All' },
  { id: 'warmup', label: 'Warm-up' },
  { id: 'push', label: 'Push' },
  { id: 'pull', label: 'Pull' },
  { id: 'shoulders-arms', label: 'Shoulders & arms' },
  { id: 'legs-hips', label: 'Legs & hips' },
  { id: 'core', label: 'Core' },
  { id: 'recovery', label: 'Recovery' },
  { id: 'posture', label: 'Posture' },
  { id: 'face-grooming', label: 'Face & grooming' },
];

export default function ExerciseLibrary() {
  const [cat, setCat] = useState<ExerciseCategory | 'all'>('all');
  const [q, setQ] = useState('');
  const list = EXERCISES.filter((e) => (cat === 'all' || e.category === cat) && (!q || `${e.name} ${e.muscles.join(' ')}`.toLowerCase().includes(q.toLowerCase())));
  return (
    <div className="stack">
      <BackLink href="#/train" label="Train" />
      <h1>Exercise library</h1>
      <p className="muted">{EXERCISES.length} home exercises. No gym, no pull-up bar; a wall, sturdy furniture, water bottles and a backpack at most.</p>
      <input type="search" placeholder="Search exercises or muscles" aria-label="Search exercises" value={q} onChange={(e) => setQ(e.target.value)} />
      <div className="chips" role="group" aria-label="Category">
        {CATS.map((c) => (
          <button key={c.id} type="button" className="chip" aria-pressed={cat === c.id} onClick={() => setCat(c.id)}>
            {c.label}
          </button>
        ))}
      </div>
      <div className="list card">
        {list.length === 0 && <p className="muted">No matches.</p>}
        {list.map((e) => (
          <a key={e.id} className="list-item" href={`#/train/exercise/${e.id}`} style={{ color: 'inherit', textDecoration: 'none' }}>
            <div style={{ width: 64, flex: 'none' }}>
              <ExerciseFigure exerciseId={e.id} compact />
            </div>
            <div className="main">
              <div className="t">{e.name}</div>
              <div className="s">
                {e.muscles.slice(0, 3).join(', ')} · {e.equipment.join(', ')} · level {e.difficulty}
              </div>
            </div>
            <Icon name="next" />
          </a>
        ))}
      </div>
    </div>
  );
}
