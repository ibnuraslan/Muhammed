import { useMemo, useState } from 'react';
import { exerciseById, lessonsByTrack } from '../../app/content';
import { useOccurrenceMap, useToday } from '../../app/hooks';
import { BarChart, DataTable, LineChart } from '../../components/charts';
import { Icon, SectionTitle, Segmented } from '../../components/ui';
import { computeDay, isStrength } from '../../domain/daily';
import { addDays, dateRange, diffDays, formatHuman, weekday, WEEKDAY_SHORT } from '../../domain/date';
import { dateForDay, finalReviewDate, lastProgrammeDate } from '../../domain/programme';
import { dueCount } from '../../domain/srs';
import { useAppState } from '../../storage/store';

export default function ProgressPage() {
  const s = useAppState();
  const { today } = useToday();
  const occ = useOccurrenceMap();
  const cfg = s.kv.programme;
  const [tab, setTab] = useState<'overview' | 'training' | 'learning' | 'life'>('overview');
  const start = cfg.startDate;
  const end = lastProgrammeDate(cfg);
  const lastShown = today < start ? start : today > end ? end : today;

  // Per-day status for the calendar (computed only for past/today; future is "planned").
  const dayStatus = useMemo(() => {
    const m = new Map<string, { label: string; cls: string; ratio: number | null }>();
    if (today < start) return m;
    for (const d of dateRange(start, lastShown)) {
      const plan = computeDay({
        date: d, today, programme: cfg, schedule: s.kv.schedule, settings: s.kv.settings, profile: s.kv.profile,
        tasks: Object.values(s.col.tasks), occurrences: occ, sessions: Object.values(s.col.sessions), attempts: Object.values(s.col.attempts), lessons: lessonsByTrack(),
      });
      const r = plan.score.ratio;
      const anyLogged = plan.actions.some((a) => a.state === 'done' || a.state === 'excused');
      m.set(d, {
        ratio: r,
        label: r === null ? 'Rest / recovery' : !anyLogged && d < today ? 'Nothing logged' : `${plan.score.completed}/${plan.score.eligible} planned actions`,
        cls: r === null ? 's-rest' : r >= 0.999 ? 's-done' : r > 0 ? 's-part' : '',
      });
    }
    return m;
  }, [today, start, lastShown, cfg, s.kv.schedule, s.kv.settings, s.kv.profile, s.col.tasks, occ, s.col.sessions, s.col.attempts]);

  const sessions = Object.values(s.col.sessions).filter((x) => x.status === 'done');
  const strength = sessions.filter((x) => isStrength(x.templateId));
  const weeks = Math.ceil(cfg.days / 7);
  const currentWeek = Math.min(weeks, Math.max(1, Math.floor(diffDays(start, lastShown) / 7) + 1));
  const perWeek = Array.from({ length: currentWeek }, (_, i) => {
    const ws = dateForDay(cfg, i * 7 + 1), we = addDays(ws, 6);
    return { label: `W${i + 1}`, value: today < start ? null : strength.filter((x) => x.date >= ws && x.date <= we).length, detail: `${sessions.filter((x) => x.date >= ws && x.date <= we).length} sessions incl. mobility` };
  });

  // Exercise picker for like-for-like history
  const exIds = [...new Set(strength.flatMap((x) => x.exercises.filter((e) => e.phase === 'main' && e.sets.some((st) => !st.skipped)).map((e) => e.exerciseId)))];
  const [ex, setEx] = useState<string>('');
  const exId = ex || exIds[0] || '';
  const exSeries = strength
    .filter((x) => x.exercises.some((e) => e.exerciseId === exId))
    .sort((a, b) => a.date.localeCompare(b.date))
    .map((x) => {
      const sets = x.exercises.filter((e) => e.exerciseId === exId).flatMap((e) => e.sets.filter((st) => !st.skipped && st.value !== null));
      const best = Math.max(0, ...sets.map((st) => st.value ?? 0));
      const loads = [...new Set(sets.map((st) => st.load || 'bodyweight'))].join(', ');
      return { label: formatHuman(x.date, { weekday: false }), value: sets.length ? best : null, detail: loads };
    });
  const exLoads = new Set(exSeries.map((d) => d.detail));

  const sleepLogs = Object.values(s.col.sleep).filter((x) => x.hours !== null).sort((a, b) => a.date.localeCompare(b.date));
  const avgSleep = sleepLogs.length ? Math.round((sleepLogs.reduce((n, x) => n + (x.hours ?? 0), 0) / sleepLogs.length) * 10) / 10 : null;

  const attempts = Object.values(s.col.attempts).filter((a) => a.completedAt);
  const tracks = ['en', 'ar', 'ur', 'ru', 'zh'] as const;
  const foodDays = new Set(Object.values(s.col.foodLogs).filter((f) => f.done).map((f) => f.date));
  const grooming = s.kv.grooming.filter((g) => g.enabled);
  const content = Object.values(s.col.content).filter((c) => !c.deletedAt);
  const tasksDone = Object.values(s.col.occurrences).filter((o) => o.completedAt && !o.templateId.startsWith('sys:')).length;

  // Calendar grid: from the Sunday on/before start to the final review date
  const gridStart = addDays(start, -weekday(start));
  const grid = dateRange(gridStart, finalReviewDate(cfg));

  return (
    <div className="stack">
      <h1>Progress</h1>
      <Segmented value={tab} onChange={setTab} label="Progress section" options={[{ value: 'overview', label: 'Calendar' }, { value: 'training', label: 'Training' }, { value: 'learning', label: 'Learning' }, { value: 'life', label: 'Life & work' }]} />

      {tab === 'overview' && (
        <>
          <div className="grid-auto">
            <a className="tile" href="#/progress/review"><span className="k">Weekly review</span><span className="v">Week {currentWeek}</span></a>
            {!s.kv.settings.hideReferenceBoard && <a className="tile" href="#/progress/references"><span className="k">Private references</span><span className="v">Photos</span></a>}
            {!s.kv.settings.hideAppearance && <a className="tile" href="#/progress/body"><span className="k">Body journal</span><span className="v">Optional</span></a>}
            <a className="tile" href="#/progress/final"><span className="k">Final review</span><span className="v">{formatHuman(finalReviewDate(cfg))}</span></a>
          </div>
          <SectionTitle title="Programme calendar" />
          <div className="card stack-sm">
            <div className="cal" role="grid" aria-label="Programme calendar">
              {WEEKDAY_SHORT.map((d) => <span key={d} className="dow">{d}</span>)}
              {grid.map((d) => {
                const inProg = d >= start && d <= finalReviewDate(cfg);
                if (!inProg) return <span key={d} className="cal-day out" />;
                const st = dayStatus.get(d);
                const future = d > today;
                const final = d === finalReviewDate(cfg);
                return (
                  <a key={d} href={final ? '#/progress/final' : `#/progress/day/${d}`} className={`cal-day ${future ? 'future' : ''} ${d === today ? 'today' : ''} ${st?.cls ?? ''}`} aria-label={`${formatHuman(d, { year: true })}${d === today ? ' (today)' : ''}: ${final ? 'final review' : future ? 'planned' : st?.label ?? ''}`}>
                    {Number(d.slice(8))}
                    <span className="mark">{final ? '★' : future ? '' : st?.cls === 's-done' ? '●' : st?.cls === 's-part' ? '◐' : st?.cls === 's-rest' ? '–' : '○'}</span>
                  </a>
                );
              })}
            </div>
            <small className="muted">● all planned actions done · ◐ some · ○ none logged · – rest / recovery · blank = future (planned, not completed). Day 1 = {formatHuman(start, { year: true })}.</small>
          </div>
          <div className="grid-2">
            <div className="tile"><span className="k">Strength sessions finished</span><span className="v">{strength.length}</span></div>
            <div className="tile"><span className="k">Lessons completed</span><span className="v">{new Set(attempts.map((a) => a.lessonId)).size}</span></div>
            <div className="tile"><span className="k">Tasks completed</span><span className="v">{tasksDone}</span></div>
            <div className="tile"><span className="k">Avg logged sleep</span><span className="v">{avgSleep === null ? '—' : `${avgSleep} h`}</span><span className="k">{sleepLogs.length} nights logged</span></div>
          </div>
        </>
      )}

      {tab === 'training' && (
        <>
          <SectionTitle title="Strength sessions per programme week" />
          <div className="card"><BarChart data={perWeek} title="Strength sessions per week" unit="sessions" maxValue={4} /></div>
          <SectionTitle title="Same exercise over time" />
          <div className="card stack-sm">
            {exIds.length === 0 ? (
              <p className="muted">Log a strength session to see like-for-like history.</p>
            ) : (
              <>
                <select aria-label="Exercise" value={exId} onChange={(e) => setEx(e.target.value)}>
                  {exIds.map((id) => <option key={id} value={id}>{exerciseById(id)?.name ?? id}</option>)}
                </select>
                <LineChart data={exSeries} title={`Best set: ${exerciseById(exId)?.name}`} unit={exerciseById(exId)?.measure === 'time' ? 's' : 'reps'} />
                {exLoads.size > 1 && <div className="banner warn">Different loads appear in this history ({[...exLoads].join('; ')}). Compare only sessions with the same load.</div>}
                <small className="faint">Best submaximal set per session for this exact variation. No maximal tests are needed.</small>
              </>
            )}
          </div>
          <SectionTitle title="Readiness & soreness (optional logs)" />
          <div className="card">
            <LineChart data={Object.values(s.col.readiness).sort((a, b) => a.at.localeCompare(b.at)).slice(-20).map((r) => ({ label: formatHuman(r.date, { weekday: false }), value: r.energy }))} title="Pre-session energy" unit="/5" />
          </div>
        </>
      )}

      {tab === 'learning' && (
        <>
          <SectionTitle title="Languages" />
          <div className="card table-scroll">
            <table className="data">
              <thead><tr><th>Track</th><th>Distinct lessons</th><th>Minutes</th><th>Cards</th><th>Due</th></tr></thead>
              <tbody>
                {tracks.map((t) => (
                  <tr key={t}>
                    <td>{t.toUpperCase()}</td>
                    <td>{new Set(attempts.filter((a) => a.track === t).map((a) => a.lessonId)).size} / {lessonsByTrack()[t].length}</td>
                    <td>{attempts.filter((a) => a.track === t).reduce((n, a) => n + a.minutes, 0)}</td>
                    <td>{Object.values(s.col.reviews).filter((r) => r.track === t).length}</td>
                    <td>{dueCount(Object.values(s.col.reviews), today, t)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <small className="faint">No proficiency scores — speaking is self-assessed.</small>
          </div>
          <SectionTitle title="English self-rated confidence" />
          <div className="card">
            <LineChart data={attempts.filter((a) => a.track === 'en' && a.confidence !== null).sort((a, b) => a.date.localeCompare(b.date)).map((a) => ({ label: formatHuman(a.date, { weekday: false }), value: a.confidence }))} title="Self-rated confidence" unit="/5" />
          </div>
          <SectionTitle title="Study minutes per week" />
          <div className="card">
            <BarChart
              data={Array.from({ length: currentWeek }, (_, i) => {
                const ws = dateForDay(cfg, i * 7 + 1), we = addDays(ws, 6);
                return { label: `W${i + 1}`, value: today < start ? null : attempts.filter((a) => a.date >= ws && a.date <= we).reduce((n, a) => n + a.minutes, 0) };
              })}
              title="Study minutes"
              unit="min"
            />
          </div>
        </>
      )}

      {tab === 'life' && (
        <>
          <SectionTitle title="Sleep (logged nights only)" />
          <div className="card">
            <BarChart data={sleepLogs.slice(-21).map((x) => ({ label: formatHuman(x.date, { weekday: false }), value: x.hours }))} title="Hours slept" unit="h" />
            <small className="faint">Planned opportunity on your main template is shown in Plan › Schedule. No sleep “score”.</small>
          </div>
          <SectionTitle title="Meals & groceries" />
          <div className="card stack-sm">
            <p style={{ margin: 0 }}>Days with at least one meal checked: <strong>{foodDays.size}</strong></p>
            <a className="btn small" href="#/nutrition">Nutrition</a>
          </div>
          <SectionTitle title="Grooming & mobility" />
          <div className="card">
            <DataTable head={['Item', 'Cadence', 'Last done']} rows={grooming.map((g) => [g.title, g.cadence, g.lastDone ? formatHuman(g.lastDone) : '—'])} />
            <p style={{ margin: '6px 0 0' }}>Posture/face/walk sessions finished: <strong>{sessions.filter((x) => !isStrength(x.templateId)).length}</strong></p>
          </div>
          <SectionTitle title="Channels" />
          <div className="card">
            <dl className="kv">
              <dt>Published (logged)</dt><dd>{content.filter((c) => c.stage === 'Published').length}</dd>
              <dt>In progress</dt><dd>{content.filter((c) => c.stage !== 'Published').length}</dd>
              <dt>Time recorded</dt><dd>{content.reduce((n, c) => n + c.spentMin, 0)} min</dd>
              <dt>Estimated (open items)</dt><dd>{content.filter((c) => c.stage !== 'Published').reduce((n, c) => n + (c.estMin ?? 0), 0)} min</dd>
            </dl>
            <small className="faint">No views or revenue are tracked or invented.</small>
          </div>
          <SectionTitle title="Activity history" />
          <div className="card list">
            {Object.values(s.col.activity).sort((a, b) => b.at.localeCompare(a.at)).slice(0, 25).map((a) => (
              <div key={a.id} className="list-item" style={{ minHeight: 36 }}>
                <span className="main"><span className="s">{formatHuman(a.date)} · {a.at.slice(11, 16)} UTC</span><br />{a.text}</span>
              </div>
            ))}
            {Object.keys(s.col.activity).length === 0 && <p className="muted">No activity yet.</p>}
          </div>
        </>
      )}
      <a className="btn ghost small" href="#/settings/data">
        Export data <Icon name="next" size={16} />
      </a>
    </div>
  );
}
