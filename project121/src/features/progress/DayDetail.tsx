import { exerciseById } from '../../app/content';
import { useDayPlan, useToday } from '../../app/hooks';
import { BackLink, SectionTitle } from '../../components/ui';
import { formatHM, formatHuman, isValidDate } from '../../domain/date';
import { lessonById } from '../../app/content';
import { useAppState } from '../../storage/store';

export default function DayDetail({ date }: { date: string }) {
  const s = useAppState();
  const { today } = useToday();
  const valid = isValidDate(date);
  const plan = useDayPlan(valid ? date : today);
  if (!valid) return <p>Invalid date.</p>;
  const sessions = Object.values(s.col.sessions).filter((x) => x.date === date && x.status === 'done');
  const attempts = Object.values(s.col.attempts).filter((a) => a.date === date && a.completedAt);
  const review = s.col.dailyReviews[date];
  const sleep = s.col.sleep[date];
  const meals = Object.values(s.col.foodLogs).filter((f) => f.date === date && f.done);
  const future = date > today;
  return (
    <div className="stack">
      <BackLink href="#/progress" label="Progress" />
      <h1>{formatHuman(date, { year: true })}</h1>
      <small className="muted">
        {plan.position.kind === 'day' ? `Day ${plan.position.day} · ${plan.position.phase.name}` : ''} {future ? '· planned (future — nothing can be completed in advance)' : date === today ? '· today' : '· past'}
      </small>
      <div className="card">
        <strong>{plan.score.ratio === null ? plan.score.label : `${plan.score.completed} of ${plan.score.eligible} planned actions completed`}</strong>
        {plan.score.excused > 0 && <p className="muted">{plan.score.excused} skipped / rest (not counted against the day)</p>}
        {plan.score.adHocDone > 0 && <p className="muted">{plan.score.adHocDone} extra (unplanned) tasks done</p>}
        <div className="list">
          {plan.actions.map((a) => (
            <div key={a.id} className="list-item" style={{ minHeight: 40 }}>
              <span className="main">
                {a.state === 'done' ? '✓' : a.state === 'excused' ? '–' : a.state === 'rest' ? '◦' : '○'} {a.title}
              </span>
            </div>
          ))}
        </div>
        <a className="btn small" href={`#/today?date=${date}`}>Open day checklist</a>
      </div>
      <SectionTitle title="Training logged" />
      <div className="card">
        {sessions.length === 0 && <p className="muted">No session logged.</p>}
        {sessions.map((x) => (
          <div key={x.id} className="stack-sm">
            <strong>{x.title}</strong>
            <small className="muted">
              {x.startedAt.slice(11, 16)} UTC · template v{x.templateVersion} · level {x.level}
              {x.energyAfter ? ` · energy after ${x.energyAfter}/5` : ''}
              {x.soreness ? ` · soreness ${x.soreness}/5` : ''}
            </small>
            <div className="table-scroll">
              <table className="data">
                <thead><tr><th>Exercise</th><th>Sets</th></tr></thead>
                <tbody>
                  {x.exercises.filter((e) => e.sets.length || e.skipped).map((e) => (
                    <tr key={e.uid}>
                      <td>{exerciseById(e.exerciseId)?.name}{e.substitutedFrom ? ` (sub for ${exerciseById(e.substitutedFrom)?.name})` : ''}{e.painFlag ? ' · pain noted' : ''}</td>
                      <td>{e.skipped && !e.sets.length ? 'skipped' : e.sets.map((st) => (st.skipped ? 'skip' : `${st.value}${st.side ? st.side[0].toUpperCase() : ''}${st.load ? `@${st.load}` : ''}`)).join(', ')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {x.notes && <p className="muted">{x.notes}</p>}
          </div>
        ))}
      </div>
      <SectionTitle title="Learning logged" />
      <div className="card list">
        {attempts.length === 0 && <p className="muted">No lessons logged.</p>}
        {attempts.map((a) => (
          <div key={a.id} className="list-item">
            <span className="main">
              <span className="t">{lessonById(a.lessonId)?.title ?? a.lessonId}</span>
              <br />
              <span className="s">
                {a.track.toUpperCase()} · {a.minutes} min · {a.total ? `${a.correct}/${a.total} checked` : 'no checked items'}
                {a.confidence ? ` · confidence ${a.confidence}/5` : ''}
              </span>
            </span>
          </div>
        ))}
      </div>
      <SectionTitle title="Other logs" />
      <div className="card">
        <dl className="kv">
          <dt>Meals checked</dt><dd>{meals.length ? meals.map((m) => m.slot).join(', ') : '—'}</dd>
          <dt>Sleep</dt><dd>{sleep ? `${sleep.bedtime !== null ? formatHM(sleep.bedtime) : '?'} → ${sleep.wake !== null ? formatHM(sleep.wake) : '?'}${sleep.hours ? ` (${sleep.hours} h)` : ''}` : 'not logged'}</dd>
          <dt>Energy</dt><dd>{review?.energy ? `${review.energy}/5` : 'not logged'}</dd>
          <dt>Learned</dt><dd>{review?.learned || '—'}</dd>
          <dt>Improve</dt><dd>{review?.improve || '—'}</dd>
        </dl>
        <small className="faint">Missing data is shown as missing, never as zero.</small>
      </div>
    </div>
  );
}
