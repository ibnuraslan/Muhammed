import type { ExerciseDef } from '../content/types';
import { WORKOUTS, workoutById, type ModuleItem, type WorkoutSlot, type WorkoutTemplate } from '../content/workouts/templates';

/* ------------------------------------------------------------------ */
/* Day → planned session                                               */
/* ------------------------------------------------------------------ */

export type DayTrainingKind = 'strength' | 'posture' | 'walk' | 'rest';

export interface DayTraining {
  kind: DayTrainingKind;
  templateId: string | null;
  label: string;
  /** Sequence number of this strength session within the programme (0-based), if strength. */
  strengthIndex?: number;
}

/** Strength days per 7-day cycle position for 3 and 4 sessions/week. */
const CYCLE_3: DayTrainingKind[] = ['strength', 'posture', 'strength', 'walk', 'strength', 'posture', 'rest'];
const CYCLE_4: (string | DayTrainingKind)[] = ['upper-a', 'lower-a', 'posture', 'upper-b', 'lower-b', 'walk', 'rest'];

/**
 * Deterministic mapping from relative programme day (1-based) to the planned
 * training. Day 1 is position 0 regardless of weekday. Four sessions/week only
 * apply from Phase 2 (week 3) when the user chose 4.
 */
export function trainingForDay(day: number, sessionsPerWeek: 3 | 4): DayTraining {
  const pos = (day - 1) % 7;
  const week = Math.floor((day - 1) / 7) + 1;
  if (sessionsPerWeek === 4 && week >= 3) {
    const k = CYCLE_4[pos];
    if (k === 'posture') return { kind: 'posture', templateId: 'posture', label: 'Posture & Mobility' };
    if (k === 'walk') return { kind: 'walk', templateId: 'walk', label: 'Easy walk & mobility' };
    if (k === 'rest') return { kind: 'rest', templateId: null, label: 'Rest day' };
    const w = workoutById(k)!;
    return { kind: 'strength', templateId: w.id, label: w.name };
  }
  const kind = CYCLE_3[pos];
  if (kind === 'strength') {
    // Count strength days before this one to alternate A/B.
    let idx = 0;
    for (let d = 1; d < day; d++) if (CYCLE_3[(d - 1) % 7] === 'strength') idx++;
    const id = idx % 2 === 0 ? 'fb-a' : 'fb-b';
    return { kind, templateId: id, label: workoutById(id)!.name, strengthIndex: idx };
  }
  if (kind === 'posture') return { kind, templateId: 'posture', label: 'Posture & Mobility' };
  if (kind === 'walk') return { kind, templateId: 'walk', label: 'Easy walk & mobility' };
  return { kind: 'rest', templateId: null, label: 'Rest day' };
}

/* ------------------------------------------------------------------ */
/* Training level (follows completed sessions, not the calendar)       */
/* ------------------------------------------------------------------ */

const LEVEL_THRESHOLDS = [0, 6, 14, 26, 38]; // completed strength sessions needed for level 1..5

export function levelFromCompleted(completedStrength: number): number {
  let lvl = 1;
  LEVEL_THRESHOLDS.forEach((t, i) => {
    if (completedStrength >= t) lvl = i + 1;
  });
  return lvl;
}

export function trainingLevel(phaseByDate: number, completedStrength: number, holdLevel: number | null): number {
  const l = Math.min(phaseByDate, levelFromCompleted(completedStrength));
  return Math.max(1, holdLevel ? Math.min(l, holdLevel) : l);
}

/* ------------------------------------------------------------------ */
/* Session building                                                    */
/* ------------------------------------------------------------------ */

export type SessionOption = 'recommended' | 'easy' | 'short' | 'recovery';

export interface PlannedExercise {
  uid: string; // unique within the session
  slotKey?: string;
  exerciseId: string;
  phase: 'warmup' | 'main' | 'cooldown';
  sets: number;
  range: { min: number; max: number };
  restSec: number;
  note?: string;
}

export interface SessionPlan {
  templateId: string;
  templateVersion: number;
  option: SessionOption;
  title: string;
  level: number;
  items: PlannedExercise[];
  estMinutes: number;
}

export type ExerciseLookup = (id: string) => Pick<ExerciseDef, 'measure' | 'sided' | 'secPerRep' | 'restSec' | 'startRange' | 'name'> | undefined;

/** Per-user progression state: slot key → chain index. */
export type ProgressionState = Record<string, number>;

export function chainIndexFor(slot: WorkoutSlot, state: ProgressionState): number {
  const raw = state[slot.key] ?? slot.startIndex ?? 0;
  return Math.max(0, Math.min(slot.chain.length - 1, raw));
}

function moduleToPlanned(m: ModuleItem, phase: 'warmup' | 'cooldown', i: number, lookup: ExerciseLookup): PlannedExercise {
  const ex = lookup(m.exerciseId);
  return {
    uid: `${phase}-${i}-${m.exerciseId}`,
    exerciseId: m.exerciseId,
    phase,
    sets: m.sets,
    range: { min: m.target, max: m.target },
    restSec: 0,
    note: ex ? undefined : 'Exercise details unavailable',
  };
}

export function buildSession(
  templateId: string,
  option: SessionOption,
  level: number,
  state: ProgressionState,
  lookup: ExerciseLookup,
  opts: { firstSessions?: boolean } = {},
): SessionPlan {
  let tpl: WorkoutTemplate | undefined = workoutById(templateId);
  if (!tpl) throw new Error(`Unknown workout ${templateId}`);
  if (option === 'recovery' && tpl.kind === 'strength') tpl = workoutById('posture')!;
  const items: PlannedExercise[] = [];
  const lvl = Math.max(1, Math.min(5, level));

  const warm = option === 'short' ? tpl.warmup.slice(0, 2) : tpl.warmup;
  warm.forEach((m, i) => items.push(moduleToPlanned(m, 'warmup', i, lookup)));

  let slots = tpl.main;
  if (option === 'short') {
    const key = slots.filter((s) => s.key3);
    slots = (key.length ? key : slots).slice(0, 3);
  }
  slots.forEach((slot, i) => {
    let idx = chainIndexFor(slot, state);
    let sets = slot.sets[lvl - 1];
    if (opts.firstSessions && lvl === 1) sets = Math.min(sets, 1);
    if (option === 'easy') {
      idx = Math.max(0, idx - 1);
      sets = Math.max(1, sets - 1);
    }
    if (option === 'short') sets = Math.min(sets, 2);
    const exId = slot.chain[idx];
    const ex = lookup(exId);
    const range = slot.range && ex?.measure !== 'time' ? slot.range : ex?.startRange ?? slot.range ?? { min: 8, max: 12 };
    items.push({
      uid: `main-${i}-${slot.key}`,
      slotKey: slot.key,
      exerciseId: exId,
      phase: 'main',
      sets,
      range: option === 'easy' ? { min: range.min, max: Math.max(range.min, Math.round((range.min + range.max) / 2)) } : range,
      restSec: slot.restSec ?? ex?.restSec ?? 60,
      note: slot.note,
    });
  });

  const cool = option === 'short' ? tpl.cooldown.slice(-1) : tpl.cooldown;
  cool.forEach((m, i) => items.push(moduleToPlanned(m, 'cooldown', i, lookup)));

  const plan: SessionPlan = {
    templateId: tpl.id,
    templateVersion: tpl.version,
    option,
    title: option === 'recommended' ? tpl.name : `${tpl.name} · ${option}`,
    level: lvl,
    items,
    estMinutes: 0,
  };
  plan.estMinutes = estimateMinutes(plan, lookup);
  return plan;
}

const TRANSITION_SEC = 20;

/** Duration estimate incl. rest and transitions; uses the top of each range. */
export function estimateSeconds(plan: Pick<SessionPlan, 'items'>, lookup: ExerciseLookup): number {
  let total = 0;
  for (const it of plan.items) {
    const ex = lookup(it.exerciseId);
    const sides = ex?.sided ? 2 : 1;
    const perSet = ex?.measure === 'time' ? it.range.max * sides : it.range.max * (ex?.secPerRep ?? 3) * sides;
    const sideSwitch = sides === 2 ? 5 : 0;
    total += it.sets * (perSet + sideSwitch) + Math.max(0, it.sets - 1) * it.restSec + TRANSITION_SEC;
  }
  return total;
}

export function estimateMinutes(plan: Pick<SessionPlan, 'items'>, lookup: ExerciseLookup): number {
  return Math.ceil(estimateSeconds(plan, lookup) / 60);
}

export function allTemplates(): WorkoutTemplate[] {
  return WORKOUTS;
}

/* ------------------------------------------------------------------ */
/* Readiness gate                                                      */
/* ------------------------------------------------------------------ */

export const RED_FLAGS = [
  'Chest pain, pressure or tightness',
  'Fainting or near-fainting',
  'Severe breathlessness at rest',
  'Severe dizziness or confusion',
  'Heavy or ongoing bleeding',
  'Sudden severe pain or a new injury',
] as const;

export interface ReadinessInput {
  energy: 1 | 2 | 3 | 4 | 5;
  sleepHours: number | null;
  pain: 'none' | 'soreness' | 'sharp';
  ill: boolean;
  redFlags: string[];
  /** A known medical exercise restriction exists and is not cleared for this activity. */
  restrictionNotCleared: boolean;
  /** A private health reminder is active (a symptom the user wants checked before strenuous training). */
  healthCheckPending: boolean;
}

export type ReadinessChoice = SessionOption | 'rest';

export interface ReadinessResult {
  stop: boolean;
  allowed: ReadinessChoice[];
  recommended: ReadinessChoice;
  messages: string[];
}

export function evaluateReadiness(r: ReadinessInput, kind: DayTrainingKind): ReadinessResult {
  const messages: string[] = [];
  if (r.redFlags.length) {
    return {
      stop: true,
      allowed: ['rest'],
      recommended: 'rest',
      messages: [
        'Do not exercise today. These symptoms need medical attention.',
        'If symptoms are severe or sudden (for example chest pain, fainting, heavy bleeding or severe breathlessness), contact emergency services (in Saudi Arabia: 997 for ambulance; 911 also works in many regions) or go to the nearest emergency department.',
      ],
    };
  }
  if (kind === 'rest') {
    return { stop: false, allowed: ['rest', 'recovery'], recommended: 'rest', messages: ['Planned rest day. Resting is a fully successful day.'] };
  }
  if (r.ill) {
    messages.push('You reported feeling unwell: rest, fluids and food come first. Gentle mobility only if you genuinely feel up to it.');
    return { stop: false, allowed: ['rest', 'recovery'], recommended: 'rest', messages };
  }
  if (r.pain === 'sharp') {
    messages.push('Sharp or joint pain: skip strength work today and avoid anything that hurts. If it persists, get it checked by a clinician or physiotherapist.');
    return { stop: false, allowed: ['rest', 'recovery'], recommended: 'recovery', messages };
  }
  if (r.restrictionNotCleared) {
    messages.push('You have a medical exercise restriction that is not yet cleared. Stick to clinician-approved activity; strength sessions stay locked until you mark clearance in Settings › Health.');
    return { stop: false, allowed: ['rest', 'recovery'], recommended: 'recovery', messages };
  }
  const allowed: ReadinessChoice[] = kind === 'strength' ? ['recommended', 'easy', 'short', 'recovery', 'rest'] : ['recommended', 'short', 'rest'];
  let recommended: ReadinessChoice = 'recommended';
  if (r.healthCheckPending && kind === 'strength') {
    messages.push('Reminder you set privately: get the symptom you noted assessed by a clinician before strenuous training. Until then, the easy or short option is suggested.');
    recommended = 'easy';
    allowed.splice(allowed.indexOf('recommended'), 1);
  }
  const lowSleep = r.sleepHours !== null && r.sleepHours < 6;
  if (r.energy <= 2 || lowSleep) {
    messages.push(lowSleep ? 'Short sleep last night: an easier or shorter session is a smart choice.' : 'Low energy: an easier or shorter session still counts.');
    if (kind === 'strength') recommended = 'short';
  } else if (r.pain === 'soreness' && kind === 'strength') {
    messages.push('Normal muscle soreness: the easy option keeps you moving without piling on fatigue.');
    if (recommended === 'recommended') recommended = 'easy';
  }
  return { stop: false, allowed, recommended, messages };
}

/* ------------------------------------------------------------------ */
/* Progression engine                                                  */
/* ------------------------------------------------------------------ */

export interface SetRecord {
  reps: number | null; // or seconds for timed
  side?: 'left' | 'right' | null;
  load?: string;
  rir?: number | null;
  skipped?: boolean;
}

export interface ExerciseSessionRecord {
  date: string;
  exerciseId: string;
  plannedSets: number;
  range: { min: number; max: number };
  sets: SetRecord[];
  painFlag: boolean;
}

export interface ProgressionSuggestion {
  slotKey: string;
  exerciseId: string;
  action: 'progress' | 'hold' | 'regress';
  nextExerciseId?: string;
  message: string;
}

function sessionMetTop(r: ExerciseSessionRecord): boolean {
  const done = r.sets.filter((s) => !s.skipped && s.reps !== null);
  if (!done.length) return false;
  const bySideCount = new Map<string, number>();
  for (const s of done) bySideCount.set(s.side ?? 'both', (bySideCount.get(s.side ?? 'both') ?? 0) + 1);
  const setsDone = Math.min(...bySideCount.values());
  if (setsDone < r.plannedSets) return false;
  const allTop = done.every((s) => (s.reps ?? 0) >= r.range.max);
  const effortOk = done.every((s) => s.rir === null || s.rir === undefined || s.rir >= 1);
  return allTop && effortOk;
}

function sessionBelowMin(r: ExerciseSessionRecord): boolean {
  const done = r.sets.filter((s) => !s.skipped && s.reps !== null);
  return done.length === 0 || done.some((s) => (s.reps ?? 0) < r.range.min);
}

/**
 * Suggest progress / hold / regress from the two most recent sessions with the
 * same exercise. Never suggests progress when a health flag is active.
 */
export function suggestProgression(
  slot: WorkoutSlot,
  currentIndex: number,
  history: ExerciseSessionRecord[],
  healthFlag: boolean,
): ProgressionSuggestion {
  const exerciseId = slot.chain[currentIndex];
  const recent = history.filter((h) => h.exerciseId === exerciseId).sort((a, b) => b.date.localeCompare(a.date)).slice(0, 2);
  const base = { slotKey: slot.key, exerciseId };
  if (recent.some((r) => r.painFlag)) {
    return currentIndex > 0
      ? { ...base, action: 'regress', nextExerciseId: slot.chain[currentIndex - 1], message: 'Pain was noted recently. Step back to the easier variation until it feels comfortable.' }
      : { ...base, action: 'hold', message: 'Pain was noted recently. Keep this variation easy, reduce reps, or rest. Seek advice if it persists.' };
  }
  if (recent.length >= 2 && recent.every(sessionBelowMin)) {
    return currentIndex > 0
      ? { ...base, action: 'regress', nextExerciseId: slot.chain[currentIndex - 1], message: 'Two sessions below the target range. An easier variation will let you build clean reps.' }
      : { ...base, action: 'hold', message: 'Below the range twice — reduce the rep target or keep practising this variation.' };
  }
  if (healthFlag) return { ...base, action: 'hold', message: 'Progression paused while a health flag is active.' };
  if (recent.length >= 2 && recent.every(sessionMetTop)) {
    if (currentIndex < slot.chain.length - 1) {
      return {
        ...base,
        action: 'progress',
        nextExerciseId: slot.chain[currentIndex + 1],
        message: 'Top of the range with good effort on two sessions. You can try the next variation — start at the bottom of the range.',
      };
    }
    return {
      ...base,
      action: 'progress',
      message: exerciseId.startsWith('backpack')
        ? 'Top of the range twice. Add a small amount to the backpack (about 1 kg, e.g. one book) and return to the bottom of the range.'
        : 'Top of the range twice. Slow the lowering phase to 3 seconds or pause briefly at the hardest point before adding anything else.',
    };
  }
  return { ...base, action: 'hold', message: 'Keep this variation. Aim for clean reps toward the top of the range with 2–3 reps in reserve.' };
}
