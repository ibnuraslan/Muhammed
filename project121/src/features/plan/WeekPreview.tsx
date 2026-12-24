import { useMemo, useState } from 'react';
import { lessonsByTrack } from '../../app/content';
import { useOccurrenceMap, useToday } from '../../app/hooks';
import { BackLink, CATEGORY_COLORS } from '../../components/ui';
import { computeDay } from '../../domain/daily';
import { addDays, formatDuration, formatHuman } from '../../domain/date';
import { useAppState } from '../../storage/store';

const SHOW: string[] = ['training', 'language', 'channel', 'task', 'planning', 'recovery'];

export default function WeekPreview() {
  const s = useAppState();
  const { today } = useToday();
  const occ = useOccurrenceMap();
  const [start, setStart] = useState(today);
  const days = useMemo(
    () =>
      Array.from({ length: 7 }, (_, i) => addDays(start, i)).map((date) =>
        computeDay({
          date, today, programme: s.kv.programme, schedule: s.kv.schedule, settings: s.kv.settings, profile: s.kv.profile,
          tasks: Object.values(s.col.tasks), occurrences: occ, sessions: Object.values(s.col.sessions), attempts: Object.values(s.col.attempts), lessons: lessonsByTrack(),
        }),
      ),
    [start, today, s, occ],
  );
  const totals: Record<string, number> = {};
  for (const d of days) for (const b of d.solution.blocks) if (!b.fixed || SHOW.includes(b.category)) totals[b.category] = (totals[b.category] ?? 0) + b.duration;
  const max = Math.max(1, ...days.map((d) => d.solution.flexibleLoad));

  return (
    <div className="stack">
      <BackLink href="#/plan" label="Plan" />
      <h1>Week preview</h1>
      <div className="row between">
        <button type="button" className="btn small" onClick={() => setStart(addDays(start, -7))}>← Previous</button>
        <strong>{formatHuman(start)} – {formatHuman(addDays(start, 6))}</strong>
        <button type="button" className="btn small" onClick={() => setStart(addDays(start, 7))}>Next →</button>
      </div>
      <div className="card">
        <h3>Planned flexible time by category</h3>
        <table className="data">
          <thead><tr><th>Category</th><th>Minutes this week</th></tr></thead>
          <tbody>
            {Object.entries(totals).filter(([c]) => SHOW.includes(c)).sort((a, b) => b[1] - a[1]).map(([c, m]) => (
              <tr key={c}><td><span className="cat-dot" style={{ background: CATEGORY_COLORS[c], display: 'inline-block', marginRight: 6 }} />{c}</td><td>{formatDuration(m)}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="stack-sm">
        {days.map((d) => (
          <a key={d.date} className="card tight" href={`#/today?date=${d.date}`} style={{ textDecoration: 'none', color: 'inherit' }}>
            <div className="row between">
              <strong>{formatHuman(d.date)}{d.date === today ? ' · today' : ''}</strong>
              <small className="muted">{d.template.name}</small>
            </div>
            <div className="meter" aria-hidden style={{ marginTop: 6 }}>
              <i style={{ width: `${(d.solution.flexibleLoad / max) * 100}%` }} />
            </div>
            <small className="muted">
              {d.training.label} · {d.actions.filter((a) => a.planned).length} planned actions · flexible {formatDuration(d.solution.flexibleLoad)} · free {formatDuration(d.solution.freeMinutes)}
            </small>
            {(d.solution.overbooked || d.solution.conflicts.length > 0) && (
              <div className="badge warm" style={{ marginTop: 4 }}>
                {d.solution.unplaced.length + d.solution.conflicts.length} conflict{d.solution.unplaced.length + d.solution.conflicts.length === 1 ? '' : 's'}: {[...d.solution.unplaced.map((u) => u.item.title), ...d.solution.conflicts.map((c) => c.message)].join('; ')}
              </div>
            )}
            {d.tasks.filter((t) => t.template.deadline === d.date).length > 0 && <div className="badge danger" style={{ marginTop: 4 }}>deadline today</div>}
          </a>
        ))}
      </div>
    </div>
  );
}
