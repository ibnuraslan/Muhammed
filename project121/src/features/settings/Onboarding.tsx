import { useState } from 'react';
import { navigate } from '../../app/router';
import { Field, Icon, Toggle } from '../../components/ui';
import type { ScheduleConfig } from '../../content/schedules';
import { formatHM, isValidDate, isValidTimeZone, parseHM, WEEKDAY_SHORT } from '../../domain/date';
import { GOAL_LABELS, type GoalId, type UserProfile } from '../../storage/schema';
import { store, useAppState } from '../../storage/store';

export interface ScheduleAnswers {
  wake: string;
  morningMosqueEnd: string;
  officeStart: string;
  officeEnd: string;
  eveningMosqueStart: string;
  eveningMosqueEnd: string;
  bedtime: string;
  fridayStart: string;
  fridayEnd: string;
  officeDays: number[];
}

/** Apply simple schedule answers to the editable templates (anchors only). */
export function applyScheduleAnswers(schedule: ScheduleConfig, a: ScheduleAnswers): ScheduleConfig {
  const m = (s: string, fallback: number) => parseHM(s) ?? fallback;
  const templates = schedule.templates.map((t) => ({
    ...t,
    blocks: t.blocks.map((b) => {
      if (b.id === 'fajr' && t.id !== 'fasting') return { ...b, start: m(a.wake, b.start), end: m(a.morningMosqueEnd, b.end) };
      if (b.id === 'office' && (t.id === 'workday' || t.id === 'production')) return { ...b, start: m(a.officeStart, b.start), end: m(a.officeEnd, b.end) };
      if (b.id === 'mosque-pm' && t.id !== 'fasting') return { ...b, start: m(a.eveningMosqueStart, b.start), end: m(a.eveningMosqueEnd, b.end) };
      if (b.id === 'sleep' && t.id !== 'fasting') return { ...b, start: m(a.bedtime, b.start), end: m(a.wake, b.end) };
      if (b.id === 'jumuah') return { ...b, start: m(a.fridayStart, b.start), end: m(a.fridayEnd, b.end) };
      return b;
    }),
  }));
  const weekdayMap: Record<number, string> = {};
  for (let d = 0; d < 7; d++) weekdayMap[d] = a.officeDays.includes(d) ? 'workday' : d === 5 ? 'friday' : 'dayoff';
  return { ...schedule, templates, weekdayMap };
}

const STEPS = ['Privacy', 'Programme', 'About you', 'Schedule', 'Goals'] as const;

export function Onboarding({ rerun }: { rerun?: boolean }) {
  const s = useAppState();
  const [step, setStep] = useState(0);
  const [p, setP] = useState<UserProfile>(s.kv.profile);
  const [prog, setProg] = useState(s.kv.programme);
  const [settings, setSettings] = useState(s.kv.settings);
  const work = s.kv.schedule.templates.find((t) => t.id === 'workday');
  const fri = s.kv.schedule.templates.find((t) => t.id === 'friday');
  const get = (tpl: typeof work, id: string, k: 'start' | 'end', fb: string) => {
    const b = tpl?.blocks.find((x) => x.id === id);
    return b ? formatHM(b[k]) : fb;
  };
  const [sch, setSch] = useState<ScheduleAnswers>({
    wake: get(work, 'fajr', 'start', '05:00'),
    morningMosqueEnd: get(work, 'fajr', 'end', '06:00'),
    officeStart: get(work, 'office', 'start', '07:00'),
    officeEnd: get(work, 'office', 'end', '16:00'),
    eveningMosqueStart: get(work, 'mosque-pm', 'start', '17:00'),
    eveningMosqueEnd: get(work, 'mosque-pm', 'end', '20:00'),
    bedtime: get(work, 'sleep', 'start', '21:15'),
    fridayStart: get(fri, 'jumuah', 'start', '11:15'),
    fridayEnd: get(fri, 'jumuah', 'end', '13:15'),
    officeDays: p.officeDays,
  });
  const [err, setErr] = useState<string | null>(null);

  const sleepMin = (() => {
    const bed = parseHM(sch.bedtime), wake = parseHM(sch.wake);
    if (bed === null || wake === null) return null;
    return wake > bed ? wake - bed : 1440 - bed + wake;
  })();

  const next = () => {
    setErr(null);
    if (step === 1) {
      if (!isValidDate(prog.startDate)) return setErr('Start date is invalid.');
      if (!isValidTimeZone(prog.timezone)) return setErr('Time zone is not recognised (example: Asia/Riyadh).');
      if (prog.days < 7 || prog.days > 400) return setErr('Programme length should be between 7 and 400 days.');
    }
    if (step === 3) {
      for (const [k, v] of Object.entries(sch)) if (typeof v === 'string' && parseHM(v) === null) return setErr(`Time "${k}" must be HH:MM.`);
    }
    if (step < STEPS.length - 1) setStep(step + 1);
    else void finish();
  };

  const finish = async () => {
    await store.setKV('profile', { ...p, officeDays: sch.officeDays });
    await store.setKV('programme', prog);
    await store.setKV('schedule', applyScheduleAnswers(s.kv.schedule, sch));
    await store.setKV('settings', { ...settings, onboardingDone: true });
    navigate('/today');
  };

  const moveGoal = (i: number, dir: -1 | 1) => {
    const g = [...p.goals];
    const j = i + dir;
    if (j < 0 || j >= g.length) return;
    [g[i], g[j]] = [g[j], g[i]];
    setP({ ...p, goals: g });
  };

  return (
    <main className="page" style={{ paddingBottom: 40 }}>
      <div className="stack">
        <div className="row between">
          <div>
            <h1>{rerun ? 'Edit setup' : 'Set up PROJECT 121'}</h1>
            <small className="muted">
              Step {step + 1} of {STEPS.length}: {STEPS[step]} · everything is optional and editable later
            </small>
          </div>
          {rerun && (
            <a className="btn ghost small" href="#/settings">
              Cancel
            </a>
          )}
        </div>
        <div className="dots" aria-hidden>
          {STEPS.map((x, i) => (
            <i key={x} className={i <= step ? 'on' : ''} />
          ))}
        </div>
        {err && (
          <div className="banner danger" role="alert">
            {err}
          </div>
        )}

        {step === 0 && (
          <div className="card stack">
            <div className="row">
              <Icon name="shield" />
              <h2>Your data stays on this device</h2>
            </div>
            <ul className="stack-sm" style={{ paddingLeft: 18, margin: 0 }}>
              <li>No account, no cloud, no analytics, no AI service. Nothing you enter is sent anywhere.</li>
              <li>The app is a public website (e.g. GitHub Pages), but that site only serves code. Your entries are saved in this browser’s storage on this phone.</li>
              <li>Local storage is <strong>not encrypted</strong>: anyone using this unlocked phone and browser could see it. Clearing browser data deletes it — export backups regularly.</li>
              <li>Stored on the device: your name (optional), schedule, tasks, training and study logs, food checklist, optional notes and measurements, and any photos/recordings you choose to add.</li>
              <li>Photos and audio are never requested until you choose to add them.</li>
            </ul>
            <p className="muted">This is educational planning software, not medical advice. See Settings › Evidence & Safety.</p>
          </div>
        )}

        {step === 1 && (
          <div className="card stack">
            <h2>Programme settings</h2>
            <p className="muted">Pre-filled with the default programme: 121 days from Friday 25 December 2026 (Asia/Riyadh), final review on 25 April 2027.</p>
            <div className="grid-2">
              <Field label="Start date (Day 1)">
                <input type="date" value={prog.startDate} onChange={(e) => setProg({ ...prog, startDate: e.target.value })} />
              </Field>
              <Field label="Number of days">
                <input type="number" min={7} max={400} value={prog.days} onChange={(e) => setProg({ ...prog, days: Number(e.target.value) || 121 })} />
              </Field>
            </div>
            <Field label="Time zone (IANA)" hint="Used for “today”, so dates stay correct even if the phone changes zone.">
              <input type="text" value={prog.timezone} onChange={(e) => setProg({ ...prog, timezone: e.target.value.trim() })} />
            </Field>
            <Field label="App name">
              <input type="text" value={settings.appName} maxLength={40} onChange={(e) => setSettings({ ...settings, appName: e.target.value })} />
            </Field>
          </div>
        )}

        {step === 2 && (
          <div className="card stack">
            <h2>About you (private, optional)</h2>
            <Field label="Display name">
              <input type="text" value={p.displayName} onChange={(e) => setP({ ...p, displayName: e.target.value })} autoComplete="off" />
            </Field>
            <Toggle checked={p.adultConfirmed} onChange={(v) => setP({ ...p, adultConfirmed: v })} label="I confirm I am an adult (18+)" />
            <div className="grid-2">
              <Field label="Age">
                <input type="number" min={18} max={100} value={p.age ?? ''} onChange={(e) => setP({ ...p, age: e.target.value ? Number(e.target.value) : null })} />
              </Field>
              <Field label="Height (cm)">
                <input type="number" min={100} max={230} value={p.heightCm ?? ''} onChange={(e) => setP({ ...p, heightCm: e.target.value ? Number(e.target.value) : null })} />
              </Field>
              <Field label="Weight (kg), optional">
                <input type="number" min={30} max={250} value={p.weightKg ?? ''} onChange={(e) => setP({ ...p, weightKg: e.target.value ? Number(e.target.value) : null })} />
              </Field>
              <Field label="Training experience">
                <select value={p.experience} onChange={(e) => setP({ ...p, experience: e.target.value as UserProfile['experience'] })}>
                  <option value="new">New / returning after a long break</option>
                  <option value="some">Some experience</option>
                  <option value="regular">Train regularly</option>
                </select>
              </Field>
            </div>
            <Field label="Injuries or areas to be careful with">
              <textarea value={p.injuries} onChange={(e) => setP({ ...p, injuries: e.target.value })} />
            </Field>
            <Toggle
              checked={p.restriction.has}
              onChange={(v) => setP({ ...p, restriction: { ...p.restriction, has: v } })}
              label="A clinician has given me an exercise restriction"
              hint="Strength sessions stay locked to recovery until you mark clearance."
            />
            {p.restriction.has && <Toggle checked={p.restriction.cleared} onChange={(v) => setP({ ...p, restriction: { ...p.restriction, cleared: v } })} label="I have clearance for the planned home training" />}
            <Toggle
              checked={p.healthCheck.active}
              onChange={(v) => setP({ ...p, healthCheck: { ...p.healthCheck, active: v } })}
              label="Remind me to get a symptom checked before strenuous training"
              hint="For example a recurring symptom you have not had assessed yet. Stored only on this phone."
            />
            {p.healthCheck.active && (
              <Field label="Private note (optional)">
                <input type="text" value={p.healthCheck.note} onChange={(e) => setP({ ...p, healthCheck: { ...p.healthCheck, note: e.target.value } })} />
              </Field>
            )}
          </div>
        )}

        {step === 3 && (
          <div className="card stack">
            <h2>Your fixed commitments</h2>
            <p className="muted">These become protected anchors. Prayer and mosque times are entered by you — the app never calculates them.</p>
            <div className="grid-2">
              <Field label="Wake">
                <input type="time" value={sch.wake} onChange={(e) => setSch({ ...sch, wake: e.target.value })} />
              </Field>
              <Field label="Morning mosque/personal time ends">
                <input type="time" value={sch.morningMosqueEnd} onChange={(e) => setSch({ ...sch, morningMosqueEnd: e.target.value })} />
              </Field>
              <Field label="Office starts">
                <input type="time" value={sch.officeStart} onChange={(e) => setSch({ ...sch, officeStart: e.target.value })} />
              </Field>
              <Field label="Office ends">
                <input type="time" value={sch.officeEnd} onChange={(e) => setSch({ ...sch, officeEnd: e.target.value })} />
              </Field>
              <Field label="Evening mosque leave">
                <input type="time" value={sch.eveningMosqueStart} onChange={(e) => setSch({ ...sch, eveningMosqueStart: e.target.value })} />
              </Field>
              <Field label="Evening return">
                <input type="time" value={sch.eveningMosqueEnd} onChange={(e) => setSch({ ...sch, eveningMosqueEnd: e.target.value })} />
              </Field>
              <Field label="Bedtime" hint={sleepMin !== null ? `Sleep opportunity: ${Math.floor(sleepMin / 60)}h ${sleepMin % 60}m` : undefined}>
                <input type="time" value={sch.bedtime} onChange={(e) => setSch({ ...sch, bedtime: e.target.value })} />
              </Field>
            </div>
            {sleepMin !== null && sleepMin < 7 * 60 && <div className="banner warn">Less than 7 hours of sleep opportunity. Consider an earlier bedtime — the planner never shortens sleep to fit tasks.</div>}
            <fieldset style={{ border: 0, padding: 0 }}>
              <legend className="muted" style={{ marginBottom: 6 }}>
                Office days
              </legend>
              <div className="chips">
                {WEEKDAY_SHORT.map((d, i) => (
                  <button key={d} type="button" className="chip" aria-pressed={sch.officeDays.includes(i)} onClick={() => setSch({ ...sch, officeDays: sch.officeDays.includes(i) ? sch.officeDays.filter((x) => x !== i) : [...sch.officeDays, i] })}>
                    {d}
                  </button>
                ))}
              </div>
            </fieldset>
            <div className="grid-2">
              <Field label="Friday commitments from">
                <input type="time" value={sch.fridayStart} onChange={(e) => setSch({ ...sch, fridayStart: e.target.value })} />
              </Field>
              <Field label="Friday commitments until">
                <input type="time" value={sch.fridayEnd} onChange={(e) => setSch({ ...sch, fridayEnd: e.target.value })} />
              </Field>
            </div>
            <small className="faint">All blocks (study, workout, channels, meals) can be fine-tuned later in Plan › Schedule.</small>
          </div>
        )}

        {step === 4 && (
          <div className="card stack">
            <h2>Goals & priorities</h2>
            <p className="muted">Reorder or switch off goals. Disabled goals disappear from the daily plan.</p>
            <ol className="list" style={{ paddingLeft: 0, margin: 0, listStyle: 'none' }}>
              {p.goals.map((g, i) => (
                <li key={g.id} className="list-item">
                  <input type="checkbox" aria-label={`Enable ${GOAL_LABELS[g.id as GoalId]}`} checked={g.enabled} onChange={() => setP({ ...p, goals: p.goals.map((x) => (x.id === g.id ? { ...x, enabled: !x.enabled } : x)) })} style={{ width: 22, height: 22 }} />
                  <span className="main t">{GOAL_LABELS[g.id as GoalId]}</span>
                  <button type="button" className="icon-btn" aria-label={`Move ${GOAL_LABELS[g.id as GoalId]} up`} onClick={() => moveGoal(i, -1)}>
                    <Icon name="up" />
                  </button>
                  <button type="button" className="icon-btn" aria-label={`Move ${GOAL_LABELS[g.id as GoalId]} down`} onClick={() => moveGoal(i, 1)}>
                    <Icon name="down" />
                  </button>
                </li>
              ))}
            </ol>
            <Field label="Arabic starting point">
              <select value={p.languageLevels.ar} onChange={(e) => setP({ ...p, languageLevels: { ...p.languageLevels, ar: e.target.value as 'zero' } })}>
                <option value="zero">Starting from zero</option>
                <option value="some">I know some words</option>
                <option value="conversational">I can hold simple conversations</option>
              </select>
            </Field>
            <Field label="Food to avoid / allergies (optional)">
              <input type="text" value={p.food.allergies} onChange={(e) => setP({ ...p, food: { ...p.food, allergies: e.target.value } })} />
            </Field>
            <div className="grid-2">
              <Toggle checked={p.food.fridge} onChange={(v) => setP({ ...p, food: { ...p.food, fridge: v } })} label="Fridge available" />
              <Toggle checked={p.food.freezer} onChange={(v) => setP({ ...p, food: { ...p.food, freezer: v } })} label="Freezer available" />
            </div>
          </div>
        )}

        <div className="row between">
          <button type="button" className="btn ghost" onClick={() => (step === 0 ? undefined : setStep(step - 1))} disabled={step === 0}>
            Back
          </button>
          <div className="row">
            {step < STEPS.length - 1 && step > 0 && (
              <button type="button" className="btn ghost" onClick={() => setStep(step + 1)}>
                Skip
              </button>
            )}
            <button type="button" className="btn primary" onClick={next}>
              {step === STEPS.length - 1 ? 'Start' : step === 0 ? 'Continue' : 'Next'}
            </button>
          </div>
        </div>
        {step === 0 && !rerun && (
          <button type="button" className="btn ghost small" onClick={() => void store.setKV('settings', { ...settings, onboardingDone: true })}>
            Skip setup and use the defaults
          </button>
        )}
      </div>
    </main>
  );
}
