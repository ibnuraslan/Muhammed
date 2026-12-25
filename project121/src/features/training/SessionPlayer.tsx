import { useEffect, useMemo, useState } from 'react';
import { exerciseById, EXERCISES } from '../../app/content';
import { logActivity, patchOcc } from '../../app/actions';
import { usePrefersReducedMotion } from '../../app/hooks';
import { navigate } from '../../app/router';
import ExerciseFigure from '../../components/ExerciseFigure';
import { toast } from '../../components/Toast';
import { Confirm, Field, Icon, Segmented, Sheet } from '../../components/ui';
import type { LoggedExercise, WorkoutLog } from '../../storage/schema';
import { nowIso, store, useAppState } from '../../storage/store';
import { advance, completeSets, elapsedSec, makeSet, requiredEntries, restRemaining, saveSession } from './session';

function fmtClock(sec: number): string {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${m}:${String(s).padStart(2, '0')}`;
}

function useTicker(active: boolean, ms = 250): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    if (!active) return;
    const t = setInterval(() => setNow(Date.now()), ms);
    const vis = () => setNow(Date.now());
    document.addEventListener('visibilitychange', vis);
    return () => {
      clearInterval(t);
      document.removeEventListener('visibilitychange', vis);
    };
  }, [active, ms]);
  return now;
}

function lastLoadFor(sessions: WorkoutLog[], exerciseId: string, excludeId: string): string {
  const prev = sessions
    .filter((s) => s.id !== excludeId && s.status === 'done')
    .sort((a, b) => b.startedAt.localeCompare(a.startedAt))
    .flatMap((s) => s.exercises.filter((e) => e.exerciseId === exerciseId).flatMap((e) => e.sets))
    .find((st) => st.load);
  return prev?.load ?? '';
}

function HoldTimer({ seconds }: { seconds: number }) {
  const [endAt, setEndAt] = useState<number | null>(null);
  const now = useTicker(endAt !== null);
  const left = endAt ? Math.max(0, Math.ceil((endAt - now) / 1000)) : seconds;
  useEffect(() => {
    if (endAt && left === 0 && document.visibilityState === 'visible') navigator.vibrate?.(200);
  }, [endAt, left]);
  return (
    <div className="row">
      <span className="big-num" aria-live="polite" style={{ fontSize: '1.8rem' }}>
        {fmtClock(left)}
      </span>
      {endAt === null || left === 0 ? (
        <button type="button" className="btn small" onClick={() => setEndAt(Date.now() + seconds * 1000)}>
          <Icon name="play" size={16} /> Start {seconds}s timer
        </button>
      ) : (
        <button type="button" className="btn small" onClick={() => setEndAt(null)}>
          Stop
        </button>
      )}
    </div>
  );
}

function SubstituteSheet({ ex, onPick, onClose }: { ex: LoggedExercise; onPick: (id: string) => void; onClose: () => void }) {
  const def = exerciseById(ex.exerciseId);
  const planned = exerciseById(ex.plannedExerciseId);
  const options = [def?.easier, def?.harder, ex.plannedExerciseId !== ex.exerciseId ? ex.plannedExerciseId : undefined]
    .filter((x): x is string => !!x && !!exerciseById(x));
  const samePattern = EXERCISES.filter((e) => e.pattern === (planned?.pattern ?? def?.pattern) && e.id !== ex.exerciseId && !options.includes(e.id));
  return (
    <Sheet title="Substitute exercise" onClose={onClose}>
      <div className="stack">
        <p className="muted">Your log records what you actually did; the planned exercise stays in history.</p>
        {def?.substitutions?.length ? (
          <ul style={{ margin: 0, paddingLeft: 18 }} className="muted">
            {def.substitutions.map((x) => (
              <li key={x}>{x}</li>
            ))}
          </ul>
        ) : null}
        <div className="list">
          {[...options, ...samePattern.map((e) => e.id)].map((id) => (
            <button key={id} type="button" className="list-item btn ghost" style={{ justifyContent: 'flex-start', textAlign: 'left' }} onClick={() => onPick(id)}>
              <span className="main">
                <span className="t">{exerciseById(id)?.name}</span>
                <br />
                <span className="s">
                  {id === def?.easier ? 'Easier · ' : id === def?.harder ? 'Harder · ' : ''}
                  {exerciseById(id)?.equipment.join(', ')}
                </span>
              </span>
            </button>
          ))}
        </div>
      </div>
    </Sheet>
  );
}

export default function SessionPlayer() {
  const s = useAppState();
  const session = s.kv.activeSessionId ? s.col.sessions[s.kv.activeSessionId] : null;
  const reduced = usePrefersReducedMotion();
  const restLeftNow = session ? restRemaining(session.restEndsAt) : 0;
  const now = useTicker(!!session && (restLeftNow > 0 || !session.pausedAt), restLeftNow > 0 ? 250 : 1000);
  const [value, setValue] = useState<number>(0);
  const [load, setLoad] = useState('');
  const [rir, setRir] = useState<string>('');
  const [note, setNote] = useState('');
  const [sub, setSub] = useState(false);
  const [confirmEnd, setConfirmEnd] = useState(false);
  const [showSteps, setShowSteps] = useState(false);
  const [finishing, setFinishing] = useState(false);
  const [energyAfter, setEnergyAfter] = useState('');
  const [soreness, setSoreness] = useState('');
  const [endNote, setEndNote] = useState('');
  const [editSet, setEditSet] = useState<string | null>(null);

  const cur = session ? session.exercises[session.cursor.exercise] : null;
  const def = cur ? exerciseById(cur.exerciseId) : undefined;
  const cursorKey = session ? `${session.cursor.exercise}-${session.cursor.set}-${session.cursor.side}-${cur?.exerciseId}` : '';

  useEffect(() => {
    if (!session || !cur) return;
    const prevSame = cur.sets[cur.sets.length - 1];
    setValue(prevSame?.value ?? (def?.measure === 'time' ? cur.range.max : cur.range.max));
    setLoad(prevSame?.load ?? lastLoadFor(Object.values(s.col.sessions), cur.exerciseId, session.id));
    setRir('');
    setNote('');
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cursorKey]);

  const restLeft = session ? restRemaining(session.restEndsAt, now) : 0;
  useEffect(() => {
    if (session?.restEndsAt && restLeft === 0) {
      if (document.visibilityState === 'visible') navigator.vibrate?.([120, 80, 120]);
      void saveSession({ ...session, restEndsAt: null });
    }
  }, [restLeft, session]);

  const totals = useMemo(() => {
    if (!session) return { done: 0, req: 0 };
    let done = 0, req = 0;
    for (const e of session.exercises) {
      if (e.skipped) continue;
      req += requiredEntries(e);
      done += Math.min(e.sets.length, requiredEntries(e));
    }
    return { done, req };
  }, [session]);

  if (!session) {
    return (
      <div className="card">
        <h2>No session in progress</h2>
        <a className="btn primary" href="#/train">
          Go to Train
        </a>
      </div>
    );
  }
  if (session.status !== 'in-progress') {
    navigate('/train');
    return null;
  }

  const update = (patch: Partial<WorkoutLog>) => saveSession({ ...session, ...patch });
  const isWarmCool = cur?.phase !== 'main';

  const logEntry = async (skipped: boolean) => {
    if (!cur) return;
    const entry = makeSet({ setIndex: session.cursor.set, side: session.cursor.side, value: skipped ? null : value, load: load.trim(), rir: rir === '' ? null : Number(rir), note: note.trim(), skipped });
    const exercises = session.exercises.map((e, i) => (i === session.cursor.exercise ? { ...e, sets: [...e.sets, entry] } : e));
    const next = { ...session, exercises };
    const nc = advance(next);
    const sided = !!def?.sided;
    // Rest after a completed set (not between left and right sides, not for warm-up/cool-down).
    const setComplete = !sided || entry.side === 'right';
    const rest = !nc.finished && !isWarmCool && setComplete && cur.restSec > 0 ? new Date(Date.now() + cur.restSec * 1000).toISOString() : null;
    await saveSession({ ...next, cursor: { exercise: nc.exercise, set: nc.set, side: nc.side }, restEndsAt: rest });
    if (nc.finished) setFinishing(true);
  };

  const skipExercise = async (pain = false) => {
    const exercises = session.exercises.map((e, i) => (i === session.cursor.exercise ? { ...e, skipped: e.sets.length === 0, painFlag: e.painFlag || pain } : e));
    const marked = { ...session, exercises };
    // Treat the current exercise as finished for navigation.
    const tmp = { ...marked, exercises: marked.exercises.map((e, i) => (i === session.cursor.exercise ? { ...e, skipped: true } : e)) };
    const nc = advance(tmp);
    await saveSession({ ...marked, cursor: { exercise: nc.exercise, set: nc.set, side: nc.side }, restEndsAt: null });
    if (pain) toast('Stopped this exercise. If pain persists or is sharp, rest and get it checked.');
    if (nc.finished) setFinishing(true);
  };

  const goto = async (idx: number) => {
    const e = session.exercises[idx];
    if (!e) return;
    const sided = exerciseById(e.exerciseId)?.sided;
    const n = e.sets.length;
    await update({ cursor: { exercise: idx, set: Math.floor(n / (sided ? 2 : 1)), side: sided ? (n % 2 === 0 ? 'left' : 'right') : null }, restEndsAt: null, exercises: session.exercises.map((x, i) => (i === idx ? { ...x, skipped: false } : x)) });
  };

  const substitute = async (id: string) => {
    const exercises = session.exercises.map((e, i) =>
      i === session.cursor.exercise ? { ...e, exerciseId: id, substitutedFrom: e.substitutedFrom ?? e.plannedExerciseId, sets: e.sets } : e,
    );
    const sided = exerciseById(id)?.sided;
    await update({ exercises, cursor: { ...session.cursor, side: sided ? 'left' : null } });
    setSub(false);
  };

  const pauseToggle = async () => {
    if (session.pausedAt) await update({ pausedMs: session.pausedMs + (Date.now() - Date.parse(session.pausedAt)), pausedAt: null, restEndsAt: session.restEndsAt ? new Date(Date.now() + restRemaining(session.restEndsAt, Date.parse(session.pausedAt)) * 1000).toISOString() : null });
    else await update({ pausedAt: nowIso() });
  };

  const finish = async () => {
    const anySets = session.exercises.some((e) => e.sets.some((x) => !x.skipped));
    const pausedMs = session.pausedAt ? session.pausedMs + (Date.now() - Date.parse(session.pausedAt)) : session.pausedMs;
    await saveSession({ ...session, status: anySets ? 'done' : 'abandoned', endedAt: nowIso(), pausedAt: null, pausedMs, restEndsAt: null, energyAfter: energyAfter ? Number(energyAfter) : null, soreness: soreness ? Number(soreness) : null, notes: endNote });
    await store.setKV('activeSessionId', null);
    if (anySets) {
      logActivity(`Finished session: ${session.title}`, session.date);
      const key = `sys:workout@${session.date}`;
      const occ = s.col.occurrences[key];
      if (occ?.status === 'skipped') await patchOcc(key, { status: 'open', skipReason: undefined });
    }
    toast(anySets ? 'Session saved' : 'Session ended — nothing was logged');
    navigate(anySets ? `/progress/day/${session.date}` : '/train');
  };

  const editValue = async (setId: string, v: number | null) => {
    const exercises = session.exercises.map((e) => ({ ...e, sets: e.sets.map((x) => (x.id === setId ? { ...x, value: v } : x)) }));
    await update({ exercises });
  };
  const deleteSet = async (setId: string) => {
    const exercises = session.exercises.map((e) => ({ ...e, sets: e.sets.filter((x) => x.id !== setId) }));
    const tmp = { ...session, exercises };
    const sided = exerciseById(exercises[session.cursor.exercise].exerciseId)?.sided;
    const n = exercises[session.cursor.exercise].sets.length;
    await saveSession({ ...tmp, cursor: { exercise: session.cursor.exercise, set: Math.floor(n / (sided ? 2 : 1)), side: sided ? (n % 2 === 0 ? 'left' : 'right') : null } });
  };

  const elapsed = elapsedSec(session, now);
  const unit = def?.measure === 'time' ? 's' : 'reps';
  const rangeText = cur ? (cur.range.min === cur.range.max ? `${cur.range.min}` : `${cur.range.min}–${cur.range.max}`) : '';
  const usesLoad = !!def?.equipment.some((e) => /backpack|bottle/i.test(e));
  const nextEx = session.exercises.slice(session.cursor.exercise + 1).find((e) => !e.skipped);

  if (finishing) {
    const loggedSets = session.exercises.reduce((n, e) => n + e.sets.filter((x) => !x.skipped).length, 0);
    return (
      <div className="stack">
        <h1>Cool-down & summary</h1>
        <div className="card">
          <dl className="kv">
            <dt>Session</dt>
            <dd>{session.title}</dd>
            <dt>Duration</dt>
            <dd>{fmtClock(elapsed)}</dd>
            <dt>Exercises done</dt>
            <dd>{session.exercises.filter((e) => e.sets.some((x) => !x.skipped)).length} of {session.exercises.length}</dd>
            <dt>Entries logged</dt>
            <dd>{loggedSets}</dd>
          </dl>
          <div className="table-scroll" style={{ marginTop: 10 }}>
            <table className="data">
              <thead>
                <tr>
                  <th>Exercise</th>
                  <th>Actual</th>
                </tr>
              </thead>
              <tbody>
                {session.exercises.filter((e) => e.phase === 'main').map((e) => (
                  <tr key={e.uid}>
                    <td>
                      {exerciseById(e.exerciseId)?.name}
                      {e.substitutedFrom && <small className="faint"> (instead of {exerciseById(e.substitutedFrom)?.name})</small>}
                    </td>
                    <td>{e.sets.filter((x) => !x.skipped).map((x) => `${x.value}${x.side ? x.side[0].toUpperCase() : ''}${x.load ? ` @${x.load}` : ''}`).join(', ') || (e.skipped ? 'skipped' : '—')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="faint">No calorie estimates. Progression suggestions appear on the Train screen after repeated sessions.</p>
        </div>
        <div className="card stack">
          <Field label="Energy now (optional)">
            <Segmented value={energyAfter} onChange={setEnergyAfter} label="Energy" options={['1', '2', '3', '4', '5'].map((v) => ({ value: v, label: v }))} />
          </Field>
          <Field label="Soreness / discomfort (optional)" hint="4–5 pauses automatic progression suggestions.">
            <Segmented value={soreness} onChange={setSoreness} label="Soreness" options={['1', '2', '3', '4', '5'].map((v) => ({ value: v, label: v }))} />
          </Field>
          <Field label="Notes">
            <textarea value={endNote} onChange={(e) => setEndNote(e.target.value)} />
          </Field>
        </div>
        <div className="row">
          <button type="button" className="btn" onClick={() => setFinishing(false)}>
            Back to session
          </button>
          <button type="button" className="btn primary grow" onClick={() => void finish()}>
            Save session
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="player">
      <div className="row between">
        <div>
          <span className="eyebrow">
            Exercise {session.cursor.exercise + 1} of {session.exercises.length}
          </span>
          <strong>{session.title}</strong>
          <br />
          <small className="muted">
            {fmtClock(elapsed)} elapsed{session.pausedAt ? ' · paused' : ''} · {totals.done}/{totals.req} entries
          </small>
        </div>
        <div className="row">
          <button type="button" className="icon-btn bordered" aria-label={session.pausedAt ? 'Resume' : 'Pause'} onClick={() => void pauseToggle()}>
            <Icon name={session.pausedAt ? 'play' : 'pause'} />
          </button>
          <button type="button" className="btn small" onClick={() => setConfirmEnd(true)}>
            End
          </button>
        </div>
      </div>
      <div className="dots" aria-label={`Exercise ${session.cursor.exercise + 1} of ${session.exercises.length}`}>
        {session.exercises.map((e, i) => (
          <i key={e.uid} className={`${completeSets(e) >= e.plannedSets || e.skipped ? 'on' : ''} ${i === session.cursor.exercise ? 'cur' : ''}`} />
        ))}
      </div>

      {session.pausedAt && (
        <div className="banner info">
          <span className="grow">Paused. Your progress is saved — you can close the app and come back.</span>
          <button type="button" className="btn small primary" onClick={() => void pauseToggle()}>
            Resume
          </button>
        </div>
      )}

      {restLeft > 0 && !session.pausedAt ? (
        <div className="rest-panel" role="timer" aria-live="off">
          <small className="muted">Rest</small>
          <div className="big-num">{fmtClock(restLeft)}</div>
          <p className="muted">Next: {def?.name} · set {session.cursor.set + 1}{session.cursor.side ? ` (${session.cursor.side})` : ''}</p>
          <div className="row" style={{ justifyContent: 'center' }}>
            <button type="button" className="btn small" onClick={() => void update({ restEndsAt: new Date(Date.parse(session.restEndsAt!) + 15000).toISOString() })}>
              +15 s
            </button>
            <button type="button" className="btn small primary" onClick={() => void update({ restEndsAt: null })}>
              Skip rest
            </button>
          </div>
          <small className="faint">Background alerts depend on your phone; the timer stays correct when you return.</small>
        </div>
      ) : null}

      {cur && def && (
        <div className="card stack">
          <div className="row between">
            <span className="badge accent">{cur.phase === 'main' ? 'Main' : cur.phase === 'warmup' ? 'Warm-up' : 'Cool-down'}</span>
            <a href={`#/train/exercise/${def.id}`} className="faint" style={{ fontSize: '0.85rem' }}>
              Full instructions
            </a>
          </div>
          <h2>{def.name}</h2>
          {cur.substitutedFrom && <small className="faint">Substituted for {exerciseById(cur.substitutedFrom)?.name}</small>}
          <div className="player-figure">
            <ExerciseFigure exerciseId={def.id} reducedMotion={reduced} />
          </div>
          <div className="row wrap">
            <span className="badge">
              Set {Math.min(session.cursor.set + 1, cur.plannedSets)} of {cur.plannedSets}
            </span>
            {session.cursor.side && <span className="badge warm">{session.cursor.side === 'left' ? 'Left side' : 'Right side'}</span>}
            <span className="badge">
              Target {rangeText} {unit}
              {def.sided ? ' / side' : ''}
            </span>
            {cur.phase === 'main' && <span className="badge">Rest {cur.restSec}s</span>}
          </div>
          <p style={{ margin: 0 }}>{def.steps[0]}</p>
          <button type="button" className="btn ghost small" aria-expanded={showSteps} onClick={() => setShowSteps(!showSteps)} style={{ alignSelf: 'flex-start' }}>
            {showSteps ? 'Hide steps' : 'Show setup, steps & safety'}
          </button>
          {showSteps && (
            <div className="stack-sm">
              <strong>Setup</strong>
              <ol style={{ margin: 0, paddingLeft: 18 }}>{def.setup.map((x) => <li key={x}>{x}</li>)}</ol>
              <strong>Movement</strong>
              <ol style={{ margin: 0, paddingLeft: 18 }}>{def.steps.map((x) => <li key={x}>{x}</li>)}</ol>
              <p><strong>Breathing:</strong> {def.breathing}</p>
              <p className="muted"><strong>Stop if:</strong> {def.stopIf.join(' · ')}</p>
            </div>
          )}
          {cur.phase === 'main' && <small className="faint">Stop the set with about 2–3 good reps left. Good form over numbers.</small>}

          {def.measure === 'time' && <HoldTimer key={cursorKey} seconds={cur.range.max} />}

          <div className="stack-sm">
            <span className="muted" style={{ fontWeight: 600, fontSize: '0.85rem' }}>
              Actual {unit}
            </span>
            <div className="stepper">
              <button type="button" className="btn" aria-label="Decrease" onClick={() => setValue(Math.max(0, value - (def.measure === 'time' ? 5 : 1)))}>
                −
              </button>
              <input type="number" inputMode="numeric" aria-label={`Actual ${unit}`} value={value} min={0} onChange={(e) => setValue(Math.max(0, Number(e.target.value) || 0))} />
              <button type="button" className="btn" aria-label="Increase" onClick={() => setValue(value + (def.measure === 'time' ? 5 : 1))}>
                +
              </button>
            </div>
          </div>
          {cur.phase === 'main' && (
            <details>
              <summary className="muted" style={{ minHeight: 40, display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
                Load, effort & note (optional)
              </summary>
              <div className="stack-sm" style={{ marginTop: 6 }}>
                {usesLoad && (
                  <Field label="Load" hint="kg or a description, e.g. “backpack + 4 books”">
                    <input type="text" value={load} onChange={(e) => setLoad(e.target.value)} />
                  </Field>
                )}
                <Field label="Reps left in reserve (RIR)">
                  <Segmented value={rir} onChange={setRir} label="RIR" options={[{ value: '', label: '–' }, { value: '0', label: '0' }, { value: '1', label: '1' }, { value: '2', label: '2' }, { value: '3', label: '3' }, { value: '4', label: '4+' }]} />
                </Field>
                <Field label="Note">
                  <input type="text" value={note} onChange={(e) => setNote(e.target.value)} />
                </Field>
              </div>
            </details>
          )}
          <div className="row wrap">
            <button type="button" className="btn small" onClick={() => void logEntry(true)}>
              Skip set
            </button>
            <button type="button" className="btn small" onClick={() => setSub(true)}>
              Substitute
            </button>
            <button type="button" className="btn small" onClick={() => void skipExercise(false)}>
              Skip exercise
            </button>
            <button type="button" className="btn small danger" onClick={() => void skipExercise(true)}>
              Pain — stop this
            </button>
          </div>

          {cur.sets.length > 0 && (
            <div>
              <small className="muted">Logged</small>
              <div className="list">
                {cur.sets.map((x, i) => (
                  <div key={x.id} className="list-item" style={{ minHeight: 44 }}>
                    <span className="main">
                      {i + 1}. {x.side ? `${x.side} · ` : ''}
                      {x.skipped ? 'skipped' : `${x.value} ${unit}`}
                      {x.load ? ` · ${x.load}` : ''}
                      {x.rir !== null ? ` · RIR ${x.rir}` : ''}
                    </span>
                    {editSet === x.id ? (
                      <input type="number" aria-label="Edit value" defaultValue={x.value ?? 0} style={{ maxWidth: 80 }} onBlur={(e) => { void editValue(x.id, Number(e.target.value)); setEditSet(null); }} autoFocus />
                    ) : (
                      <button type="button" className="btn ghost small" onClick={() => setEditSet(x.id)}>
                        Edit
                      </button>
                    )}
                    <button type="button" className="icon-btn" aria-label="Delete entry" onClick={() => void deleteSet(x.id)}>
                      <Icon name="trash" size={18} />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <small className="muted" style={{ textAlign: 'center' }}>
        {nextEx ? `Then: ${exerciseById(nextEx.exerciseId)?.name}` : 'Last exercise'}
      </small>
      <div className="action-bar">
        <button type="button" className="icon-btn" aria-label="Previous exercise" disabled={session.cursor.exercise === 0} onClick={() => void goto(session.cursor.exercise - 1)}>
          <Icon name="back" />
        </button>
        {cur && def ? (
          <button type="button" className="btn primary" onClick={() => void logEntry(false)}>
            <Icon name="check" /> Log {session.cursor.side ? `${session.cursor.side} side` : 'set'}
          </button>
        ) : (
          <button type="button" className="btn primary" onClick={() => setFinishing(true)}>
            Finish
          </button>
        )}
        <button
          type="button"
          className="icon-btn"
          aria-label={session.cursor.exercise < session.exercises.length - 1 ? 'Next exercise' : 'Finish session'}
          onClick={() => (session.cursor.exercise < session.exercises.length - 1 ? void goto(session.cursor.exercise + 1) : setFinishing(true))}
        >
          <Icon name="next" />
        </button>
      </div>

      {sub && cur && <SubstituteSheet ex={cur} onPick={(id) => void substitute(id)} onClose={() => setSub(false)} />}
      {confirmEnd && (
        <Confirm
          title="End session?"
          body={<p>Logged sets are kept. You can finish now with what you have done — no make-up workouts needed.</p>}
          confirmLabel="Finish now"
          onCancel={() => setConfirmEnd(false)}
          onConfirm={() => {
            setConfirmEnd(false);
            setFinishing(true);
          }}
        />
      )}
    </div>
  );
}
