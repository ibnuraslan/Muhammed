import { useMemo, useState } from 'react';
import { lessonsByTrack } from '../../app/content';
import { BackLink, Icon } from '../../components/ui';
import { TRACKS } from '../../content/languages/meta';
import type { TrackId } from '../../content/types';
import { completedLessonIds } from '../../domain/daily';
import { useAppState } from '../../storage/store';
import { Target } from './LessonPlayer';

export default function TrackPage({ track }: { track: string }) {
  const s = useAppState();
  const meta = TRACKS.find((t) => t.id === track);
  const [q, setQ] = useState('');
  const [onlyFav, setOnlyFav] = useState(false);
  const lessons = useMemo(() => (meta ? lessonsByTrack()[meta.id] : []), [meta]);
  const done = completedLessonIds(Object.values(s.col.attempts));
  const nextId = lessons.find((l) => !done.has(l.id))?.id;
  const search = useMemo(() => {
    if (!q.trim() && !onlyFav) return [];
    const n = q.trim().toLowerCase();
    return lessons.flatMap((l) =>
      l.vocab
        .filter((v) => (!onlyFav || s.kv.settings.favoritePhrases.includes(v.id)) && (!n || `${v.target} ${v.translit ?? ''} ${v.meaning}`.toLowerCase().includes(n)))
        .map((v) => ({ v, l })),
    ).slice(0, 60);
  }, [q, onlyFav, lessons, s.kv.settings.favoritePhrases]);
  if (!meta) return <p>Unknown track.</p>;
  const weeks = [...new Set(lessons.map((l) => l.week))].sort((a, b) => a - b);
  return (
    <div className="stack">
      <BackLink href="#/learn" label="Learn" />
      <span className="eyebrow">{lessons.filter((l) => done.has(l.id)).length} of {lessons.length} complete</span>
      <h1>
        {meta.name}{' '}
        <span lang={meta.lang} dir={meta.dir} className="muted">
          {meta.native}
        </span>
      </h1>
      <p className="muted">{meta.role}</p>
      <div className="row wrap">
        <input type="search" placeholder="Search words and phrases" aria-label="Search vocabulary" value={q} onChange={(e) => setQ(e.target.value)} style={{ flex: '1 1 200px' }} />
        <button type="button" className="chip" aria-pressed={onlyFav} onClick={() => setOnlyFav(!onlyFav)}>
          ★ Favourites
        </button>
        <a className="btn small" href={`#/learn/review/${meta.id}`}>
          Review {meta.name}
        </a>
      </div>
      {(q.trim() || onlyFav) && (
        <div className="card list">
          {search.length === 0 && <p className="muted">No matches.</p>}
          {search.map(({ v, l }) => (
            <a key={v.id} className="list-item" href={`#/learn/lesson/${l.id}`} style={{ color: 'inherit', textDecoration: 'none' }}>
              <div className="main">
                <Target text={v.target} track={meta.id as TrackId} translit={v.translit} />
                <div className="s">
                  {v.meaning} · lesson {l.order}
                </div>
              </div>
            </a>
          ))}
        </div>
      )}
      {weeks.map((w) => (
        <div key={w}>
          <h2 style={{ margin: '12px 2px 6px', fontSize: '0.9rem' }} className="muted">
            {meta.id === 'en' || meta.id === 'ar' ? `Week ${w}` : `Suggested week ${w}`}
          </h2>
          <div className="card list">
            {lessons.filter((l) => l.week === w).map((l) => (
              <a key={l.id} className={`list-item ${done.has(l.id) ? 'done' : ''} ${l.id === nextId ? 'current' : ''}`} href={`#/learn/lesson/${l.id}`} style={{ color: 'inherit', textDecoration: 'none' }} aria-current={l.id === nextId ? 'step' : undefined}>
                <span className={`num-pill ${l.id === nextId ? 'on' : ''}`}>{String(l.order).padStart(2, '0')}</span>
                <div className="main">
                  <div className="t">{l.title}</div>
                  <div className="s">
                    {l.topic} · {l.minutes} min {done.has(l.id) ? '· completed' : ''}
                  </div>
                </div>
                <Icon name="next" />
              </a>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
