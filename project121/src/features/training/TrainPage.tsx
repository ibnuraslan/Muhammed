import { useMemo, useState } from 'react';
import { exerciseById, lookupExercise } from '../../app/content';
import { patchOcc } from '../../app/actions';
import { useDayPlan, useToday } from '../../app/hooks';
import { navigate } from '../../app/router';
import { toast } from '../../components/Toast';
import { Field, Icon, SectionTitle, Segmented, Sheet } from '../../components/ui';
import { WORKOUTS } from '../../content/workouts/templates';
import { isStrength } from '../../domain/daily';
import { formatHuman } from '../../domain/date';
import { buildSession, chainIndexFor, evaluateReadiness, RED_FLAGS, suggestProgression, type ExerciseSessionRecord, type ReadinessChoice, type ReadinessInput, type SessionOption } from '../../domain/training';
import { nowIso, store, uid, useAppState } from '../../storage/store';
import type { WorkoutLog } from '../../storage/schema';
import { createSession, saveSession } from './session';

const OPTION_LABEL: Record<ReadinessChoice, string> = {
  recommended: 'Full session',
  easy: 'Easier version',
  short: 'Short 15–20 min',
  recovery: 'Recovery / posture',
  rest: 'Rest today',
};

export function historyRecords(sessions: WorkoutLog[]): ExerciseSessionRecord[] {
  const out: ExerciseSessionRecord[] = [];
  for (const s of sessions) {
    if (s.status !== 'done') continue;
    for (const e of s.exercises) {
      if (e.phase !== 'main' || e.skipped) continue;
      out.push({
        date: s.date,
        exerciseId: e.exerciseId,
        plannedSets: e.plannedSets,
        range: e.range,
        sets: e.sets.map((x) => ({ reps: x.value, side: x.side, load: x.load, rir: x.rir, skipped: x.skipped })),
        painFlag: e.painFlag || (s.soreness ?? 0) >= 4,
      });
    }
  }
  return out;
}

function ReadinessGate({ templateId, kind, onClose }: { templateId: string; kind: 'strength' | 'posture' | 'walk' | 'rest'; onClose: () => void }) {
  const s = useAppState();
  const { today } = useToday();
  const p = s.kv.profile;
  const [energy, setEnergy] = useState<ReadinessInput['energy']>(3);
  const [sleep, setSleep] = useState('');
  const [pain, setPain] = useState<ReadinessInput['pain']>('none');
  const [ill, setIll] = useState(false);
  const [flags, setFlags] = useState<string[]>([]);
  const input: ReadinessInput = {
    energy,
    sleepHours: sleep ? Number(sleep) : null,
    pain,
    ill,
    redFlags: flags,
    restrictionNotCleared: p.restriction.has && !p.restriction.cleared,
    healthCheckPending: p.healthCheck.active && !p.healthCheck.assessed,
  };
  const result = evaluateReadiness(input, kind);
  const [choice, setChoice] = useState<ReadinessChoice | null>(null);
  const chosen = choice && result.allowed.includes(choice) ? choice : result.recommended;
  const completedStrength = Object.values(s.col.sessions).filter((x) => x.status === 'done' && isStrength(x.templateId)).length;
  const plan = useDayPlan(today);

  const preview = useMemo(() => {
    if (chosen === 'rest') return null;
    const tpl = chosen === 'recovery' ? 'posture' : templateId;
    return buildSession(tpl, chosen as SessionOption, plan.training.level, s.kv.progression.state, lookupExercise, { firstSessions: completedStrength < 3 });
  }, [chosen, templateId, plan.training.level, s.kv.progression.state, completedStrength]);

  const start = async () => {
    const rid = uid('ready');
    await store.put('readiness', { id: rid, date: today, at: nowIso(), energy, sleepHours: input.sleepHours, pain, ill, redFlags: flags, choice: chosen, updatedAt: nowIso() });
    if (chosen === 'rest' || !preview) {
      await patchOcc(`sys:workout@${today}`, { status: 'skipped', skipReason: 'rest-readiness', completedAt: null });
      toast(result.stop ? 'Rest logged. Please seek medical help if symptoms are severe.' : 'Rest day logged — that counts.');
      onClose();
      return;
    }
    const session = createSession(preview, today, rid);
    await saveSession(session);
    await store.setKV('activeSessionId', session.id);
    navigate('/train/session');
  };

  return (
    <Sheet title="Readiness check" onClose={onClose}>
      <div className="stack">
        <Field label="Energy right now">
          <Segmented value={String(energy)} onChange={(v) => setEnergy(Number(v) as ReadinessInput['energy'])} label="Energy" options={['1', '2', '3', '4', '5'].map((v) => ({ value: v, label: v }))} />
        </Field>
        <Field label="Hours slept last night (optional)">
          <input type="number" inputMode="decimal" min={0} max={14} step={0.5} value={sleep} onChange={(e) => setSleep(e.target.value)} />
        </Field>
        <Field label="Pain">
          <Segmented value={pain} onChange={setPain} label="Pain" options={[{ value: 'none', label: 'None' }, { value: 'soreness', label: 'Normal soreness' }, { value: 'sharp', label: 'Sharp / joint pain' }]} />
        </Field>
        <label className="check">
          <input type="checkbox" checked={ill} onChange={(e) => setIll(e.target.checked)} />I feel unwell (fever, cold, stomach upset…)
        </label>
        <fieldset className="card tight" style={{ borderColor: flags.length ? 'var(--danger)' : undefined }}>
          <legend className="muted">Any of these right now?</legend>
          {RED_FLAGS.map((f) => (
            <label key={f} className="check">
              <input type="checkbox" checked={flags.includes(f)} onChange={() => setFlags(flags.includes(f) ? flags.filter((x) => x !== f) : [...flags, f])} />
              {f}
            </label>
          ))}
        </fieldset>
        {result.messages.map((m) => (
          <div key={m} className={`banner ${result.stop ? 'danger' : 'info'}`} role={result.stop ? 'alert' : 'status'}>
            {m}
          </div>
        ))}
        {!result.stop && (
          <Field label="Choose today’s session">
            <div className="chips">
              {result.allowed.map((o) => (
                <button key={o} type="button" className="chip" aria-pressed={chosen === o} onClick={() => setChoice(o)}>
                  {OPTION_LABEL[o]}
                  {o === result.recommended ? ' · suggested' : ''}
                </button>
              ))}
            </div>
          </Field>
        )}
        {preview && (
          <div className="card tight">
            <strong>{preview.title}</strong> · about {preview.estMinutes} min
            <ul style={{ margin: '6px 0 0', paddingLeft: 18 }}>
              {preview.items
                .filter((i) => i.phase === 'main' || preview.items.every((x) => x.phase !== 'main'))
                .map((i) => (
                  <li key={i.uid}>
                    {exerciseById(i.exerciseId)?.name ?? i.exerciseId} — {i.sets} × {i.range.min === i.range.max ? i.range.min : `${i.range.min}–${i.range.max}`}
                    {exerciseById(i.exerciseId)?.measure === 'time' ? ' s' : ''}
                    {exerciseById(i.exerciseId)?.sided ? ' / side' : ''}
                  </li>
                ))}
            </ul>
          </div>
        )}
        <button type="button" className="btn primary big" onClick={() => void start()}>
          {chosen === 'rest' ? 'Log rest' : 'Start session'}
        </button>
      </div>
    </Sheet>
  );
}

export default function TrainPage() {
  const s = useAppState();
  const { today } = useToday();
  const plan = useDayPlan(today);
  const [gate, setGate] = useState<{ templateId: string; kind: 'strength' | 'posture' | 'walk' | 'rest' } | null>(null);
  const active = s.kv.activeSessionId ? s.col.sessions[s.kv.activeSessionId] : null;
  const sessions = Object.values(s.col.sessions).sort((a, b) => b.startedAt.localeCompare(a.startedAt));
  const done = sessions.filter((x) => x.status === 'done');
  const history = useMemo(() => historyRecords(done), [done]);
  const healthFlag = (s.kv.profile.restriction.has && !s.kv.profile.restriction.cleared) || (s.kv.profile.healthCheck.active && !s.kv.profile.healthCheck.assessed);

  const suggestions = useMemo(() => {
    const seen = new Set<string>();
    const out = [];
    for (const w of WORKOUTS) {
      for (const slot of w.main) {
        if (seen.has(slot.key)) continue;
        seen.add(slot.key);
        const idx = chainIndexFor(slot, s.kv.progression.state);
        const sug = suggestProgression(slot, idx, history, healthFlag);
        if (sug.action !== 'hold') out.push({ sug, slot, idx });
      }
    }
    return out;
  }, [history, s.kv.progression.state, healthFlag]);

  const applySuggestion = (slotKey: string, from: number, to: number, reason: string) => {
    void store.setKV('progression', {
      state: { ...s.kv.progression.state, [slotKey]: to },
      history: [...s.kv.progression.history, { at: nowIso(), slotKey, from, to, reason }],
    });
    toast('Progression updated. Future sessions use the new variation; past logs are unchanged.');
  };

  const t = plan.training;
  return (
    <div className="stack">
      <h1>Train</h1>
      {active && active.status === 'in-progress' && (
        <a className="card accent" href="#/train/session" style={{ textDecoration: 'none', color: 'inherit' }}>
          <div className="row between">
            <span>
              <strong>Session in progress</strong>
              <br />
              <small className="muted">{active.title}</small>
            </span>
            <span className="btn primary">Resume</span>
          </div>
        </a>
      )}
      <div className="card">
        <small className="muted">Today · {formatHuman(today)}</small>
        <h2 style={{ marginTop: 4 }}>{t.label}</h2>
        <p className="muted">
          {t.kind === 'strength'
            ? `Level ${t.level}. Stop each set with 2–3 good reps left. No gym or bar needed.`
            : t.kind === 'rest'
              ? 'Planned rest. Recovery is part of training — a rest day is a fully successful day.'
              : 'Gentle, comfortable movement.'}
        </p>
        {t.templateId && (
          <button type="button" className="btn primary big block" onClick={() => setGate({ templateId: t.templateId!, kind: t.kind })} disabled={!!active && active.status === 'in-progress'}>
            Readiness check & start
          </button>
        )}
        {t.kind === 'rest' && (
          <button type="button" className="btn block" onClick={() => setGate({ templateId: 'walk', kind: 'walk' })}>
            Optional easy walk & mobility
          </button>
        )}
      </div>

      <SectionTitle title="Modules (optional, anytime)" />
      <div className="grid-auto">
        <button type="button" className="tile" onClick={() => setGate({ templateId: 'posture', kind: 'posture' })} disabled={!!active && active.status === 'in-progress'}>
          <span className="v">Posture & Mobility</span>
          <span className="k">5–10 min · gentle</span>
        </button>
        <button type="button" className="tile" onClick={() => setGate({ templateId: 'face', kind: 'posture' })} disabled={!!active && active.status === 'in-progress'}>
          <span className="v">Face & Grooming</span>
          <span className="k">3–5 min · relaxation</span>
        </button>
        <button type="button" className="tile" onClick={() => setGate({ templateId: 'walk', kind: 'walk' })} disabled={!!active && active.status === 'in-progress'}>
          <span className="v">Walk & mobility</span>
          <span className="k">15–20 min · low impact</span>
        </button>
        <a className="tile" href="#/train/grooming">
          <span className="v">Grooming checklist</span>
          <span className="k">Weekly maintenance</span>
        </a>
        <a className="tile" href="#/train/programme">
          <span className="v">Programme</span>
          <span className="k">All 121 days</span>
        </a>
        <a className="tile" href="#/train/library">
          <span className="v">Exercise library</span>
          <span className="k">Demos & form</span>
        </a>
      </div>

      {suggestions.length > 0 && (
        <>
          <SectionTitle title="Progression suggestions" />
          <div className="card stack-sm">
            <small className="faint">Based on your logged sessions. Nothing changes until you approve.</small>
            {suggestions.map(({ sug, slot, idx }) => (
              <div key={slot.key} className="list-item">
                <div className="main">
                  <div className="t">
                    {exerciseById(sug.exerciseId)?.name ?? sug.exerciseId}
                    {sug.nextExerciseId ? ` → ${exerciseById(sug.nextExerciseId)?.name ?? sug.nextExerciseId}` : ''}
                  </div>
                  <div className="s">{sug.message}</div>
                </div>
                {sug.nextExerciseId ? (
                  <button type="button" className="btn small" onClick={() => applySuggestion(slot.key, idx, slot.chain.indexOf(sug.nextExerciseId!), sug.message)}>
                    Apply
                  </button>
                ) : (
                  <span className="badge accent">tip</span>
                )}
              </div>
            ))}
          </div>
        </>
      )}

      <SectionTitle title="Recent sessions" action={<a href="#/progress">All progress</a>} />
      <div className="card">
        {done.length === 0 && <p className="muted">No sessions logged yet.</p>}
        <div className="list">
          {done.slice(0, 6).map((x) => (
            <a key={x.id} className="list-item" href={`#/progress/day/${x.date}`} style={{ color: 'inherit', textDecoration: 'none' }}>
              <div className="main">
                <div className="t">{x.title}</div>
                <div className="s">
                  {formatHuman(x.date)} · {x.exercises.filter((e) => e.sets.some((st) => !st.skipped)).length} exercises · {x.exercises.reduce((n, e) => n + e.sets.filter((st) => !st.skipped).length, 0)} sets logged
                </div>
              </div>
              <Icon name="next" />
            </a>
          ))}
        </div>
      </div>
      {gate && <ReadinessGate templateId={gate.templateId} kind={gate.kind} onClose={() => setGate(null)} />}
    </div>
  );
}
