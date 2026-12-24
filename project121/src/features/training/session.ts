/**
 * Session state helpers. A session is persisted at every meaningful step
 * (set logged, rest started, exercise changed) so closing the browser never
 * loses progress. The rest timer stores an absolute end time, so it is
 * recomputed correctly after resume and never runs negative.
 */

import { lookupExercise } from '../../app/content';
import type { SessionPlan } from '../../domain/training';
import type { LoggedExercise, SetLog, WorkoutLog } from '../../storage/schema';
import { nowIso, store, uid } from '../../storage/store';

export function createSession(plan: SessionPlan, date: string, readinessId: string | null): WorkoutLog {
  const now = nowIso();
  const exercises: LoggedExercise[] = plan.items.map((it) => ({
    uid: it.uid,
    plannedExerciseId: it.exerciseId,
    exerciseId: it.exerciseId,
    substitutedFrom: null,
    slotKey: it.slotKey,
    phase: it.phase,
    plannedSets: it.sets,
    range: it.range,
    restSec: it.restSec,
    sets: [],
    skipped: false,
    painFlag: false,
  }));
  const first = lookupExercise(exercises[0]?.exerciseId ?? '');
  return {
    id: uid('session'),
    date,
    templateId: plan.templateId,
    templateVersion: plan.templateVersion,
    option: plan.option,
    level: plan.level,
    title: plan.title,
    status: 'in-progress',
    startedAt: now,
    endedAt: null,
    pausedMs: 0,
    pausedAt: null,
    exercises,
    cursor: { exercise: 0, set: 0, side: first?.sided ? 'left' : null },
    restEndsAt: null,
    readinessId,
    energyAfter: null,
    soreness: null,
    notes: '',
    updatedAt: now,
  };
}

export async function saveSession(s: WorkoutLog): Promise<void> {
  await store.put('sessions', { ...s, updatedAt: nowIso() });
}

/** Sets required per exercise counting sides: unilateral = sets × 2 entries. */
export function requiredEntries(ex: LoggedExercise): number {
  return ex.plannedSets * (lookupExercise(ex.exerciseId)?.sided ? 2 : 1);
}

export function completedEntries(ex: LoggedExercise): number {
  return ex.sets.length;
}

/** Number of complete sets (min of left/right for unilateral). */
export function completeSets(ex: LoggedExercise): number {
  const sided = lookupExercise(ex.exerciseId)?.sided;
  if (!sided) return ex.sets.filter((s) => !s.skipped).length;
  const l = ex.sets.filter((s) => s.side === 'left' && !s.skipped).length;
  const r = ex.sets.filter((s) => s.side === 'right' && !s.skipped).length;
  return Math.min(l, r);
}

/** Next cursor after logging an entry. */
export function advance(session: WorkoutLog): WorkoutLog['cursor'] & { finished: boolean; newExercise: boolean } {
  const { exercise } = session.cursor;
  const ex = session.exercises[exercise];
  const sided = !!lookupExercise(ex.exerciseId)?.sided;
  if (!ex.skipped && ex.sets.length < requiredEntries(ex)) {
    const side = sided ? (ex.sets.length % 2 === 0 ? 'left' : 'right') : null;
    return { exercise, set: Math.floor(ex.sets.length / (sided ? 2 : 1)), side, finished: false, newExercise: false };
  }
  for (let i = exercise + 1; i < session.exercises.length; i++) {
    const e = session.exercises[i];
    if (!e.skipped && e.sets.length < requiredEntries(e)) {
      return { exercise: i, set: 0, side: lookupExercise(e.exerciseId)?.sided ? 'left' : null, finished: false, newExercise: true };
    }
  }
  return { exercise, set: 0, side: null, finished: true, newExercise: false };
}

export function makeSet(p: Omit<SetLog, 'id' | 'at'>): SetLog {
  return { ...p, id: uid('set'), at: nowIso() };
}

export function restRemaining(restEndsAt: string | null, now: number = Date.now()): number {
  if (!restEndsAt) return 0;
  return Math.max(0, Math.ceil((Date.parse(restEndsAt) - now) / 1000));
}

export function elapsedSec(s: WorkoutLog, now: number = Date.now()): number {
  const end = s.endedAt ? Date.parse(s.endedAt) : s.pausedAt ? Date.parse(s.pausedAt) : now;
  return Math.max(0, Math.round((end - Date.parse(s.startedAt) - s.pausedMs) / 1000));
}
