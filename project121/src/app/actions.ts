/**
 * Mutation helpers shared by screens. Every change that the user might regret
 * offers Undo; deletes are soft unless the user explicitly chooses permanent.
 */

import { toast, toastUndo } from '../components/Toast';
import type { DayAction } from '../domain/daily';
import { addDays, todayIn, type CivilDate } from '../domain/date';
import { occurrenceKey, type TaskOccurrence, type TaskTemplate } from '../domain/tasks';
import { nowIso, store, uid } from '../storage/store';

function today(): CivilDate {
  return todayIn(store.getState().kv.programme.timezone);
}

export function logActivity(text: string, date: CivilDate = today()): void {
  void store.put('activity', { id: uid('act'), at: nowIso(), date, text });
}

function baseOcc(key: string): TaskOccurrence {
  const [templateId, date] = key.split('@');
  return { id: key, templateId, date, status: 'open', completedAt: null, planned: true, updatedAt: nowIso() };
}

export function getOcc(key: string): TaskOccurrence | undefined {
  return store.getState().col.occurrences[key];
}

export async function patchOcc(key: string, patch: Partial<TaskOccurrence>): Promise<void> {
  const prev = getOcc(key) ?? baseOcc(key);
  await store.put('occurrences', { ...prev, ...patch, id: key, updatedAt: nowIso() });
}

async function restoreOcc(key: string, prev: TaskOccurrence | undefined): Promise<void> {
  if (prev) await store.put('occurrences', { ...prev, updatedAt: nowIso() });
  else await store.remove('occurrences', [key]);
}

/** Toggle done/undone for any day action (system or task), with Undo. */
export async function toggleAction(a: Pick<DayAction, 'id' | 'title' | 'state'>, date: CivilDate): Promise<void> {
  const prev = getOcc(a.id);
  if (a.state === 'done') {
    await patchOcc(a.id, { status: 'open', completedAt: null });
    logActivity(`Reopened: ${a.title}`, date);
    toastUndo(`Marked not done: ${a.title}`, () => void restoreOcc(a.id, prev));
  } else {
    await patchOcc(a.id, { status: 'done', completedAt: nowIso(), skipReason: undefined });
    logActivity(`Completed: ${a.title}`, date);
    toastUndo(`Done: ${a.title}`, () => void restoreOcc(a.id, prev));
  }
}

export async function skipAction(a: Pick<DayAction, 'id' | 'title'>, reason: string, date: CivilDate): Promise<void> {
  const prev = getOcc(a.id);
  await patchOcc(a.id, { status: 'skipped', skipReason: reason || 'skipped', completedAt: null });
  logActivity(`Skipped (${reason || 'no reason'}): ${a.title}`, date);
  toastUndo(`Skipped: ${a.title}`, () => void restoreOcc(a.id, prev));
}

export async function unskipAction(a: Pick<DayAction, 'id'>): Promise<void> {
  await patchOcc(a.id, { status: 'open', skipReason: undefined });
}

/* ------------------------------- Tasks ------------------------------- */

export function newTask(p: Partial<TaskTemplate> & { title: string }): TaskTemplate {
  const now = nowIso();
  const order = Object.keys(store.getState().col.tasks).length;
  return {
    id: uid('task'),
    notes: '',
    category: 'personal',
    tags: [],
    priority: 3,
    durationMin: null,
    time: null,
    deadline: null,
    reminder: false,
    recurrence: { type: 'once', date: today() },
    channelId: null,
    subtasks: [],
    energy: null,
    order,
    archived: false,
    deletedAt: null,
    createdAt: now,
    updatedAt: now,
    ...p,
    title: p.title.trim(),
  };
}

export async function saveTask(t: TaskTemplate): Promise<void> {
  await store.put('tasks', { ...t, updatedAt: nowIso() });
}

export async function softDeleteTask(t: TaskTemplate): Promise<void> {
  await store.put('tasks', { ...t, deletedAt: nowIso(), updatedAt: nowIso() });
  toastUndo(`Deleted: ${t.title}`, () => void store.put('tasks', { ...t, deletedAt: null, updatedAt: nowIso() }));
}

export async function restoreTask(t: TaskTemplate): Promise<void> {
  await store.put('tasks', { ...t, deletedAt: null, archived: false, updatedAt: nowIso() });
  toast(`Restored: ${t.title}`);
}

export async function purgeTask(t: TaskTemplate): Promise<void> {
  const occIds = Object.values(store.getState().col.occurrences).filter((o) => o.templateId === t.id).map((o) => o.id);
  await store.remove('occurrences', occIds);
  await store.remove('tasks', [t.id]);
  toast(`Permanently deleted: ${t.title}`);
}

/** Move one occurrence to another date (a one-off task moves entirely). */
export async function moveOccurrence(t: TaskTemplate, originalDate: CivilDate, to: CivilDate, snooze = false): Promise<void> {
  if (t.recurrence.type === 'once') {
    const prevT = t;
    await saveTask({ ...t, recurrence: { type: 'once', date: to } });
    toastUndo(`Moved to ${to}`, () => void saveTask(prevT));
    return;
  }
  const key = occurrenceKey(t.id, originalDate);
  const prev = getOcc(key);
  await patchOcc(key, { status: snooze ? 'snoozed' : 'moved', movedTo: to });
  toastUndo(`${snooze ? 'Snoozed' : 'Moved'} this occurrence to ${to}`, () => void restoreOcc(key, prev));
}

export async function snoozeToTomorrow(t: TaskTemplate, originalDate: CivilDate): Promise<void> {
  await moveOccurrence(t, originalDate, addDays(today(), 1), true);
}
