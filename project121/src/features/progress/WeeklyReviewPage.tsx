import { useState } from 'react';
import { lessonsByTrack } from '../../app/content';
import { useOccurrenceMap, useToday } from '../../app/hooks';
import { navigate } from '../../app/router';
import { toast } from '../../components/Toast';
import { BackLink, Field, Segmented } from '../../components/ui';
import { computeDay, isStrength } from '../../domain/daily';
import { addDays, dateRange, diffDays, formatHuman } from '../../domain/date';
import { dateForDay } from '../../domain/programme';
import { nowIso, store, useAppState } from '../../storage/store';

export default function WeeklyReviewPage({ week }: { week?: string }) {
  const s = useAppState();
  const { today } = useToday();
  const occ = useOccurrenceMap();
  const cfg = s.kv.programme;
  const maxWeek = Math.ceil(cfg.days / 7);
  const cur = Math.min(maxWeek, Math.max(1, Math.floor(diffDays(cfg.startDate, today) / 7) + 1));
  const w = Math.min(maxWeek, Math.max(1, Number(week) || cur));
  const ws = dateForDay(cfg, (w - 1) * 7 + 1);
  const we = addDays(ws, 6);
  const id = `week-${w}`;
  const prev = s.col.weeklyReviews[id];
  const [f, setF] = useState({
    wentWell: prev?.wentWell ?? '', adjust: prev?.adjust ?? '', energy: prev?.energy ? String(prev.energy) : '', priorities: prev?.priorities ?? '', nextWeek: prev?.nextWeek ?? '',
    socialComfortable: prev?.socialComfortable ?? '', socialImprove: prev?.socialImprove ?? '', socialSuccess: prev?.socialSuccess ?? '', socialNextStep: prev?.socialNextStep ?? '',
  });
  const [accepted, setAccepted] = useState<string[]>(prev?.acceptedAdjustments ?? []);

  const days = dateRange(ws, we).filter((d) => d <= today);
  const plans = days.map((d) => computeDay({ date: d, today, programme: cfg, schedule: s.kv.schedule, settings: s.kv.settings, profile: s.kv.profile, tasks: Object.values(s.col.tasks), occurrences: occ, sessions: Object.values(s.col.sessions), attempts: Object.values(s.col.attempts), lessons: lessonsByTrack() }));
  const sessions = Object.values(s.col.sessions).filter((x) => x.status === 'done' && x.date >= ws && x.date <= we);
  const strength = sessions.filter((x) => isStrength(x.templateId));
  const attempts = Object.values(s.col.attempts).filter((a) => a.completedAt && a.date >= ws && a.date <= we);
  const conflicts = plans.filter((p) => p.solution.overbooked || p.solution.conflicts.length).length;
  const eligible = plans.reduce((n, p) => n + p.score.eligible, 0);
  const completed = plans.reduce((n, p) => n + p.score.completed, 0);
  const highSoreness = sessions.some((x) => (x.soreness ?? 0) >= 4);
  const lowEnergy = Object.values(s.col.readiness).filter((r) => r.date >= ws && r.date <= we && r.energy <= 2).length >= 2;

  const suggestions: string[] = [];
  if (conflicts >= 2) suggestions.push('Several days were over capacity: move channel batching to a day off, or use the “Busy production day” template on deadline days.');
  if (highSoreness || lowEnergy) suggestions.push('Soreness or low energy was logged: hold training level next week (Train › Programme › Hold level) or use the easier option.');
  if (cfg.sessionsPerWeek === 3 && strength.length >= 3 && !highSoreness && !lowEnergy && w >= 2) suggestions.push('Three strength sessions completed with good recovery: you may switch to 4 sessions/week (upper/lower) from week 3 if it fits your schedule.');
  if (attempts.filter((a) => a.track === 'ar').length < 3 && w >= 1) suggestions.push('Fewer Arabic lessons than planned: try the 5-minute flashcard review on busy mornings.');
  if (!suggestions.length) suggestions.push('Keep next week the same — consistency is working.');

  const save = async () => {
    await store.put('weeklyReviews', { id, week: w, createdAt: prev?.createdAt ?? nowIso(), ...f, energy: f.energy ? Number(f.energy) : null, acceptedAdjustments: accepted, updatedAt: nowIso() });
    toast('Weekly review saved');
    navigate('/progress');
  };

  const field = (k: keyof typeof f, label: string) => (
    <Field label={label}>
      <textarea value={f[k]} onChange={(e) => setF({ ...f, [k]: e.target.value })} style={{ minHeight: 60 }} />
    </Field>
  );

  return (
    <div className="stack">
      <BackLink href="#/progress" label="Progress" />
      <div className="row between">
        <a className="btn small" href={`#/progress/review/${Math.max(1, w - 1)}`} aria-disabled={w <= 1}>←</a>
        <h1>Week {w} review</h1>
        <a className="btn small" href={`#/progress/review/${Math.min(maxWeek, w + 1)}`}>→</a>
      </div>
      <small className="muted">{formatHuman(ws)} – {formatHuman(we)}</small>
      <div className="card">
        <h2>What you logged</h2>
        <dl className="kv">
          <dt>Planned actions</dt><dd>{eligible ? `${completed} of ${eligible}` : 'none yet'}</dd>
          <dt>Strength sessions</dt><dd>{strength.length}</dd>
          <dt>Mobility / posture / walk</dt><dd>{sessions.length - strength.length}</dd>
          <dt>Lessons</dt><dd>{attempts.length} ({attempts.reduce((n, a) => n + a.minutes, 0)} min)</dd>
          <dt>Days over capacity</dt><dd>{conflicts}</dd>
        </dl>
      </div>
      <div className="card stack-sm">
        <h2>Suggested adjustments</h2>
        <small className="faint">Choose any you want to keep in mind. Nothing changes automatically.</small>
        {suggestions.map((sg) => (
          <label key={sg} className="check">
            <input type="checkbox" checked={accepted.includes(sg)} onChange={() => setAccepted(accepted.includes(sg) ? accepted.filter((x) => x !== sg) : [...accepted, sg])} />
            {sg}
          </label>
        ))}
      </div>
      <div className="card stack">
        <Field label="Current energy (1–5)">
          <Segmented value={f.energy} onChange={(v) => setF({ ...f, energy: v })} label="Energy" options={['1', '2', '3', '4', '5'].map((v) => ({ value: v, label: v }))} />
        </Field>
        {field('wentWell', 'What went well')}
        {field('adjust', 'What to adjust')}
        {field('priorities', 'Goal priorities for next week')}
        {field('nextWeek', 'Plans for next week')}
      </div>
      <div className="card stack">
        <h2>Confidence reflection (private, optional)</h2>
        {field('socialComfortable', 'What felt comfortable')}
        {field('socialImprove', 'What I’d like to improve')}
        {field('socialSuccess', 'A recent success, however small')}
        {field('socialNextStep', 'One small next step')}
        <small className="faint">Hesitation is not a failing. Progress is measured by your own practice, not other people’s approval.</small>
      </div>
      <button type="button" className="btn primary big" onClick={() => void save()}>Save review</button>
    </div>
  );
}
