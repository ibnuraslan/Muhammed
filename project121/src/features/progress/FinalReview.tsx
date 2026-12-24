import { exerciseById, lessonsByTrack } from '../../app/content';
import { useToday } from '../../app/hooks';
import { BackLink, SectionTitle } from '../../components/ui';
import { isStrength } from '../../domain/daily';
import { addDays, formatHuman } from '../../domain/date';
import { finalReviewDate, lastProgrammeDate, positionOf } from '../../domain/programme';
import { store, useAppState } from '../../storage/store';
import { toast } from '../../components/Toast';

/** Final review: only what was actually measured. No comparison to reference images. */
export default function FinalReview() {
  const s = useAppState();
  const { today } = useToday();
  const cfg = s.kv.programme;
  const pos = positionOf(cfg, today);
  const sessions = Object.values(s.col.sessions).filter((x) => x.status === 'done');
  const strength = sessions.filter((x) => isStrength(x.templateId));
  const attempts = Object.values(s.col.attempts).filter((a) => a.completedAt);
  const measured = Object.values(s.col.measurements).filter((m) => m.value !== null);

  // First vs latest like-for-like best set per exercise (same load only).
  const byEx = new Map<string, { date: string; best: number; load: string }[]>();
  for (const x of [...strength].sort((a, b) => a.date.localeCompare(b.date))) {
    for (const e of x.exercises) {
      const sets = e.sets.filter((st) => !st.skipped && st.value !== null);
      if (e.phase !== 'main' || !sets.length) continue;
      const load = [...new Set(sets.map((st) => st.load || 'bodyweight'))].join('+');
      const arr = byEx.get(e.exerciseId) ?? [];
      arr.push({ date: x.date, best: Math.max(...sets.map((st) => st.value!)), load });
      byEx.set(e.exerciseId, arr);
    }
  }
  const comparisons = [...byEx.entries()]
    .map(([id, arr]) => {
      const first = arr[0];
      const last = [...arr].reverse().find((a) => a.load === first.load);
      return last && last.date !== first.date ? { id, first, last } : null;
    })
    .filter(Boolean) as { id: string; first: { date: string; best: number; load: string }; last: { date: string; best: number; load: string } }[];

  const extend = () => {
    void store.setKV('programme', { ...cfg, days: cfg.days + 28 });
    toast('Programme extended by 4 weeks. History is unchanged.');
  };

  return (
    <div className="stack">
      <BackLink href="#/progress" label="Progress" />
      <h1>Final review</h1>
      <small className="muted">
        {formatHuman(cfg.startDate, { year: true })} → {formatHuman(lastProgrammeDate(cfg), { year: true })} · review day {formatHuman(finalReviewDate(cfg), { year: true })}
        {pos.kind === 'day' ? ` · ${pos.daysRemaining + 1} programme days still to go — this is a preview` : ''}
      </small>
      <div className="card">
        <h2>What you actually did</h2>
        <dl className="kv">
          <dt>Strength sessions</dt><dd>{strength.length}</dd>
          <dt>Mobility / posture / walks</dt><dd>{sessions.length - strength.length}</dd>
          <dt>Distinct lessons</dt><dd>{new Set(attempts.map((a) => a.lessonId)).size}</dd>
          <dt>Study minutes</dt><dd>{attempts.reduce((n, a) => n + a.minutes, 0)}</dd>
          {(['en', 'ar', 'ur', 'ru', 'zh'] as const).map((t) => (
            <span key={t} style={{ display: 'contents' }}>
              <dt>{t.toUpperCase()} lessons</dt>
              <dd>{new Set(attempts.filter((a) => a.track === t).map((a) => a.lessonId)).size} / {lessonsByTrack()[t].length}</dd>
            </span>
          ))}
          <dt>Tasks completed</dt><dd>{Object.values(s.col.occurrences).filter((o) => o.completedAt && !o.templateId.startsWith('sys:')).length}</dd>
          <dt>Weekly reviews written</dt><dd>{Object.keys(s.col.weeklyReviews).length}</dd>
        </dl>
      </div>
      <SectionTitle title="Strength: first vs latest (same exercise, same load)" />
      <div className="card table-scroll">
        {comparisons.length === 0 ? (
          <p className="muted">Not enough repeated like-for-like sessions to compare.</p>
        ) : (
          <table className="data">
            <thead><tr><th>Exercise</th><th>First</th><th>Latest</th></tr></thead>
            <tbody>
              {comparisons.map((c) => (
                <tr key={c.id}>
                  <td>{exerciseById(c.id)?.name}<br /><small className="faint">{c.first.load}</small></td>
                  <td>{c.first.best} ({formatHuman(c.first.date, { weekday: false })})</td>
                  <td>{c.last.best} ({formatHuman(c.last.date, { weekday: false })})</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
      {!s.kv.settings.hideAppearance && measured.length > 0 && (
        <>
          <SectionTitle title="Measurements you recorded" />
          <div className="card">
            {(['weight', 'waist', 'chest', 'arm', 'height'] as const).map((k) => {
              const m = measured.filter((x) => x.kind === k).sort((a, b) => a.date.localeCompare(b.date));
              if (m.length < 2) return null;
              return <p key={k}>{k}: {m[0].value} {m[0].unit} ({formatHuman(m[0].date)}) → {m[m.length - 1].value} {m[m.length - 1].unit} ({formatHuman(m[m.length - 1].date)})</p>;
            })}
            <small className="faint">Observations only. Not compared with any reference image.</small>
          </div>
        </>
      )}
      <SectionTitle title="English: baseline vs now" />
      <div className="card">
        <p className="muted" style={{ margin: 0 }}>Repeat the baseline prompt (English week 17, lesson 1) and, if you recorded the first one, listen to both in the lesson’s recordings list. Compare your own clarity, pauses, vocabulary variety and finished thoughts — no automated score.</p>
        <a className="btn small" href="#/learn/lesson/en-w17-l1">Open the repeat baseline lesson</a>
      </div>
      <SectionTitle title="Next" />
      <div className="card stack-sm">
        <p style={{ margin: 0 }}>A sustainable maintenance plan: 3 strength sessions a week at your current variations, daily 10–15 min English or Arabic, a weekly review, and the grooming checklist.</p>
        <div className="row wrap">
          <a className="btn primary" href="#/settings/data">Export everything</a>
          <button type="button" className="btn" onClick={extend}>Extend programme 4 weeks</button>
        </div>
        <small className="faint">The programme never wraps back to Day 1. Extending adds dates after {formatHuman(addDays(lastProgrammeDate(cfg), 0))}.</small>
      </div>
    </div>
  );
}
