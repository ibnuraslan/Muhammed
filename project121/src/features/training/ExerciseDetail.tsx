import { exerciseById } from '../../app/content';
import { usePrefersReducedMotion } from '../../app/hooks';
import ExerciseFigure from '../../components/ExerciseFigure';
import { BackLink, SectionTitle } from '../../components/ui';
import { formatHuman } from '../../domain/date';
import { useAppState } from '../../storage/store';

export default function ExerciseDetail({ id }: { id: string }) {
  const e = exerciseById(id);
  const reduced = usePrefersReducedMotion();
  const s = useAppState();
  if (!e) {
    return (
      <div className="card">
        <h2>Exercise not found</h2>
        <a className="btn" href="#/train/library">
          Library
        </a>
      </div>
    );
  }
  const history = Object.values(s.col.sessions)
    .filter((x) => x.status === 'done')
    .flatMap((x) => x.exercises.filter((ex) => ex.exerciseId === id && ex.sets.some((st) => !st.skipped)).map((ex) => ({ date: x.date, sets: ex.sets.filter((st) => !st.skipped) })))
    .sort((a, b) => b.date.localeCompare(a.date))
    .slice(0, 8);
  const unit = e.measure === 'time' ? 's' : 'reps';
  return (
    <div className="stack">
      <BackLink href="#/train/library" label="Library" />
      <h1>{e.name}</h1>
      <div className="row wrap">
        <span className="badge accent">{e.category}</span>
        <span className="badge">Level {e.difficulty}</span>
        <span className="badge">
          Start {e.startRange.min}–{e.startRange.max} {unit}
          {e.sided ? ' / side' : ''}
        </span>
        <span className="badge">Rest {e.restSec}s</span>
      </div>
      <div className="player-figure">
        <ExerciseFigure exerciseId={e.id} reducedMotion={reduced} />
      </div>
      <dl className="kv card">
        <dt>Muscles</dt>
        <dd>{e.muscles.join(', ')}</dd>
        <dt>Equipment</dt>
        <dd>{e.equipment.join(', ')}</dd>
        <dt>Easier</dt>
        <dd>{e.easier ? <a href={`#/train/exercise/${e.easier}`}>{exerciseById(e.easier)?.name}</a> : '—'}</dd>
        <dt>Harder</dt>
        <dd>{e.harder ? <a href={`#/train/exercise/${e.harder}`}>{exerciseById(e.harder)?.name}</a> : '—'}</dd>
      </dl>
      <SectionTitle title="Setup" />
      <ol className="card" style={{ margin: 0, paddingLeft: 32 }}>{e.setup.map((x) => <li key={x}>{x}</li>)}</ol>
      <SectionTitle title="Movement" />
      <ol className="card" style={{ margin: 0, paddingLeft: 32 }}>{e.steps.map((x) => <li key={x}>{x}</li>)}</ol>
      <div className="card stack-sm">
        <p><strong>Breathing:</strong> {e.breathing}</p>
        <p><strong>Finish:</strong> {e.finish}</p>
        <p><strong>Range of motion:</strong> {e.rom}</p>
      </div>
      <SectionTitle title="Common form errors" />
      <ul className="card" style={{ margin: 0, paddingLeft: 32 }}>{e.formErrors.map((x) => <li key={x}>{x}</li>)}</ul>
      <SectionTitle title="Safety" />
      <div className="card warn stack-sm">
        <ul style={{ margin: 0, paddingLeft: 18 }}>{e.safety.map((x) => <li key={x}>{x}</li>)}</ul>
        <p><strong>Stop if:</strong></p>
        <ul style={{ margin: 0, paddingLeft: 18 }}>{e.stopIf.map((x) => <li key={x}>{x}</li>)}</ul>
      </div>
      <SectionTitle title="Adaptations & substitutions" />
      <ul className="card" style={{ margin: 0, paddingLeft: 32 }}>{[...e.adaptations, ...e.substitutions].map((x) => <li key={x}>{x}</li>)}</ul>
      {e.sources?.length ? (
        <p className="faint">
          Sources:{' '}
          {e.sources.map((src) => (
            <a key={src.url} href={src.url} target="_blank" rel="noopener noreferrer">
              {src.title}
            </a>
          ))}{' '}
          (opens online)
        </p>
      ) : null}
      <SectionTitle title="Your history (same exercise)" />
      <div className="card">
        {history.length === 0 ? (
          <p className="muted">Not logged yet.</p>
        ) : (
          <table className="data">
            <thead>
              <tr><th>Date</th><th>Sets ({unit})</th></tr>
            </thead>
            <tbody>
              {history.map((h) => (
                <tr key={h.date + h.sets[0]?.id}>
                  <td>{formatHuman(h.date)}</td>
                  <td>{h.sets.map((st) => `${st.value}${st.side ? st.side[0].toUpperCase() : ''}${st.load ? ` @${st.load}` : ''}`).join(', ')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
