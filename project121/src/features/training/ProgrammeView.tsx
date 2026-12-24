import { useState } from 'react';
import { exerciseById, lookupExercise } from '../../app/content';
import { useToday } from '../../app/hooks';
import { BackLink, Segmented } from '../../components/ui';
import { workoutById } from '../../content/workouts/templates';
import { dateForDay, PHASES } from '../../domain/programme';
import { diffDays, formatHuman } from '../../domain/date';
import { buildSession, trainingForDay } from '../../domain/training';
import { store, useAppState } from '../../storage/store';

/** Every programme date with its assigned session and actual exercises. */
export default function ProgrammeView() {
  const s = useAppState();
  const { today } = useToday();
  const cfg = s.kv.programme;
  const [week, setWeek] = useState(() => {
    const d = diffDays(cfg.startDate, today);
    return Math.max(1, Math.min(Math.ceil(cfg.days / 7), Math.floor(Math.max(0, d) / 7) + 1));
  });
  const [open, setOpen] = useState<number | null>(null);
  const weeks = Math.ceil(cfg.days / 7);
  const days = Array.from({ length: 7 }, (_, i) => (week - 1) * 7 + i + 1).filter((d) => d <= cfg.days);
  const phase = PHASES.find((p) => week >= p.weeks[0] && week <= p.weeks[1]) ?? PHASES[4];
  const doneDates = new Set(Object.values(s.col.sessions).filter((x) => x.status === 'done').map((x) => x.date));

  return (
    <div className="stack">
      <BackLink href="#/train" label="Train" />
      <h1>Programme</h1>
      <div className="card stack-sm">
        <Segmented
          value={String(cfg.sessionsPerWeek)}
          onChange={(v) => void store.setKV('programme', { ...cfg, sessionsPerWeek: Number(v) as 3 | 4 })}
          label="Strength sessions per week"
          options={[
            { value: '3', label: '3 sessions / week' },
            { value: '4', label: '4 (upper/lower, from week 3)' },
          ]}
        />
        <small className="faint">Choose 4 only if you are recovering well and it fits your schedule. Difficulty follows completed sessions, not the date.</small>
        <label className="check">
          <input type="checkbox" checked={cfg.holdLevel !== null} onChange={(e) => void store.setKV('programme', { ...cfg, holdLevel: e.target.checked ? 1 : null })} />
          Hold training level at
          <select aria-label="Hold level" value={cfg.holdLevel ?? 1} disabled={cfg.holdLevel === null} onChange={(e) => void store.setKV('programme', { ...cfg, holdLevel: Number(e.target.value) })} style={{ width: 80 }}>
            {[1, 2, 3, 4, 5].map((l) => (
              <option key={l} value={l}>
                {l}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="row between">
        <button type="button" className="btn small" disabled={week <= 1} onClick={() => setWeek(week - 1)}>
          ← Week {week - 1}
        </button>
        <strong>Week {week}</strong>
        <button type="button" className="btn small" disabled={week >= weeks} onClick={() => setWeek(week + 1)}>
          Week {week + 1} →
        </button>
      </div>
      <div className="card">
        <strong>
          Phase {phase.n}: {phase.name}
        </strong>
        <p className="muted">{phase.summary}</p>
      </div>
      <div className="list card">
        {days.map((d) => {
          const date = dateForDay(cfg, d);
          const t = trainingForDay(d, cfg.sessionsPerWeek);
          const tpl = t.templateId ? workoutById(t.templateId) : null;
          const preview = t.templateId ? buildSession(t.templateId, 'recommended', phase.n, s.kv.progression.state, lookupExercise) : null;
          return (
            <div key={d} className="list-item" style={{ flexDirection: 'column', alignItems: 'stretch' }}>
              <button type="button" className="row between btn ghost" style={{ width: '100%', justifyContent: 'space-between', padding: 0 }} aria-expanded={open === d} onClick={() => setOpen(open === d ? null : d)}>
                <span style={{ textAlign: 'left' }}>
                  <strong>Day {d}</strong> · {formatHuman(date)} {date === today && <span className="badge accent">today</span>} {doneDates.has(date) && <span className="badge">logged</span>}
                  <br />
                  <small className="muted">{t.label}{preview ? ` · ~${preview.estMinutes} min` : ''}</small>
                </span>
                <span aria-hidden>{open === d ? '−' : '+'}</span>
              </button>
              {open === d && (
                <div style={{ paddingTop: 6 }}>
                  {tpl && <p className="muted">{tpl.focus}</p>}
                  {preview ? (
                    <ul style={{ margin: 0, paddingLeft: 18 }}>
                      {preview.items.map((i) => (
                        <li key={i.uid}>
                          <a href={`#/train/exercise/${i.exerciseId}`}>{exerciseById(i.exerciseId)?.name ?? i.exerciseId}</a> — {i.sets} × {i.range.min === i.range.max ? i.range.min : `${i.range.min}–${i.range.max}`}
                          {exerciseById(i.exerciseId)?.measure === 'time' ? ' s' : ''}
                          {i.phase !== 'main' ? <small className="faint"> ({i.phase})</small> : null}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="muted">Rest day. Optional easy walk. Rest is part of the plan.</p>
                  )}
                  <small className="faint">Preview at phase level {phase.n}; your actual level follows completed sessions.</small>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
