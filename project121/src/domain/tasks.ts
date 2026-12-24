/**
 * Tasks: a TaskTemplate owns the recurrence; completion belongs to a single
 * occurrence identified by the idempotent key `${templateId}@${date}`. Because
 * occurrences are *derived* (not copied ahead of time), reopening the app,
 * editing a template or restoring a backup can never duplicate them.
 */

import { addDays, diffDays, isValidDate, weekday, type CivilDate } from './date';

export type Recurrence =
  | { type: 'once'; date: CivilDate | null } // null = inbox (no date)
  | { type: 'daily'; start: CivilDate; until?: CivilDate | null }
  | { type: 'weekdays'; days: number[]; start: CivilDate; until?: CivilDate | null }
  | { type: 'weekly'; weekday: number; start: CivilDate; until?: CivilDate | null };

export type TaskCategory = 'personal' | 'work' | 'channel' | 'training' | 'language' | 'nutrition' | 'grooming' | 'health' | 'errand' | 'other';

export interface Subtask {
  id: string;
  title: string;
  done: boolean;
}

export interface TaskTemplate {
  id: string;
  title: string;
  notes: string;
  category: TaskCategory;
  tags: string[];
  priority: 1 | 2 | 3 | 4; // 1 highest
  durationMin: number | null;
  /** Fixed time (minutes) or null for flexible. */
  time: number | null;
  deadline: CivilDate | null;
  reminder: boolean;
  recurrence: Recurrence;
  channelId: string | null;
  subtasks: Subtask[];
  energy: 'low' | 'medium' | 'high' | null;
  /** Manual sort order. */
  order: number;
  archived: boolean;
  deletedAt: string | null;
  createdAt: string;
  updatedAt: string;
}

export type OccurrenceStatus = 'done' | 'skipped' | 'moved' | 'snoozed' | 'open';

/** Per-occurrence state & one-off overrides. Key = `${templateId}@${date}` (original date). */
export interface TaskOccurrence {
  id: string;
  templateId: string;
  date: CivilDate;
  status: OccurrenceStatus;
  completedAt: string | null;
  skipReason?: string;
  /** For 'moved'/'snoozed': the new date (a separate one-off occurrence is NOT created; the moved one displays on movedTo). */
  movedTo?: CivilDate | null;
  /** One-occurrence overrides. */
  title?: string;
  time?: number | null;
  durationMin?: number | null;
  /** Whether it was planned before the day started (counts in the score) or ad hoc. */
  planned: boolean;
  updatedAt: string;
}

export function occurrenceKey(templateId: string, date: CivilDate): string {
  return `${templateId}@${date}`;
}

export function occursOn(t: TaskTemplate, date: CivilDate): boolean {
  if (t.archived || t.deletedAt) return false;
  const r = t.recurrence;
  switch (r.type) {
    case 'once':
      return r.date === date;
    case 'daily':
      return date >= r.start && (!r.until || date <= r.until);
    case 'weekdays':
      return date >= r.start && (!r.until || date <= r.until) && r.days.includes(weekday(date));
    case 'weekly':
      return date >= r.start && (!r.until || date <= r.until) && weekday(date) === r.weekday;
  }
}

export interface DayTask {
  key: string;
  template: TaskTemplate;
  /** The original scheduled date of this occurrence. */
  originalDate: CivilDate;
  displayDate: CivilDate;
  occurrence: TaskOccurrence | null;
  title: string;
  time: number | null;
  durationMin: number | null;
  status: OccurrenceStatus;
}

/**
 * Tasks to show on a date: occurrences scheduled on that date (unless moved
 * away) plus occurrences moved/snoozed onto it. Exactly one entry per key.
 */
export function tasksForDate(templates: TaskTemplate[], occurrences: Map<string, TaskOccurrence>, date: CivilDate): DayTask[] {
  const out = new Map<string, DayTask>();
  for (const t of templates) {
    if (!occursOn(t, date)) continue;
    const key = occurrenceKey(t.id, date);
    const occ = occurrences.get(key) ?? null;
    if (occ && (occ.status === 'moved' || occ.status === 'snoozed') && occ.movedTo && occ.movedTo !== date) continue;
    out.set(key, toDayTask(t, date, date, occ));
  }
  for (const occ of occurrences.values()) {
    if ((occ.status === 'moved' || occ.status === 'snoozed') && occ.movedTo === date && !out.has(occ.id)) {
      const t = templates.find((x) => x.id === occ.templateId);
      if (t && !t.deletedAt && !t.archived) out.set(occ.id, toDayTask(t, occ.date, date, occ));
    }
  }
  return [...out.values()].sort(
    (a, b) => (a.time ?? 9999) - (b.time ?? 9999) || a.template.priority - b.template.priority || a.template.order - b.template.order,
  );
}

function toDayTask(t: TaskTemplate, originalDate: CivilDate, displayDate: CivilDate, occ: TaskOccurrence | null): DayTask {
  let status: OccurrenceStatus = occ?.status ?? 'open';
  if ((status === 'moved' || status === 'snoozed') && occ?.movedTo === displayDate) status = 'open';
  // A moved occurrence that was later completed keeps status 'done' via completedAt.
  if (occ?.completedAt) status = 'done';
  return {
    key: occurrenceKey(t.id, originalDate),
    template: t,
    originalDate,
    displayDate,
    occurrence: occ,
    title: occ?.title ?? t.title,
    time: occ?.time !== undefined ? occ.time : t.time,
    durationMin: occ?.durationMin !== undefined ? occ.durationMin : t.durationMin,
    status,
  };
}

/** Inbox = undated one-off tasks not yet done. */
export function inboxTasks(templates: TaskTemplate[], occurrences: Map<string, TaskOccurrence>): TaskTemplate[] {
  return templates.filter(
    (t) => !t.deletedAt && !t.archived && t.recurrence.type === 'once' && t.recurrence.date === null && !occurrences.get(occurrenceKey(t.id, 'inbox'))?.completedAt,
  );
}

/**
 * Edit "this and future": end the old series the day before `from` and
 * return a new template starting at `from` with the changes. History before
 * `from` stays attached to the old template.
 */
export function splitSeries(t: TaskTemplate, from: CivilDate, changes: Partial<TaskTemplate>, newId: string, nowIso: string): [TaskTemplate, TaskTemplate] {
  const r = t.recurrence;
  if (r.type === 'once') throw new Error('Cannot split a one-off task');
  const ended: TaskTemplate = { ...t, recurrence: { ...r, until: addDays(from, -1) }, updatedAt: nowIso };
  const nextRec = { ...(changes.recurrence ?? r), start: from } as Recurrence;
  const next: TaskTemplate = { ...t, ...changes, id: newId, recurrence: nextRec, createdAt: nowIso, updatedAt: nowIso };
  return [ended, next];
}

export function validateTask(t: Partial<TaskTemplate>): string[] {
  const e: string[] = [];
  if (!t.title || !t.title.trim()) e.push('Title is required.');
  if (t.title && t.title.length > 200) e.push('Title is too long (200 characters max).');
  if (t.durationMin !== null && t.durationMin !== undefined && (t.durationMin < 1 || t.durationMin > 600)) e.push('Duration must be between 1 and 600 minutes.');
  if (t.time !== null && t.time !== undefined && (t.time < 0 || t.time >= 1440)) e.push('Time is invalid.');
  if (t.deadline && !isValidDate(t.deadline)) e.push('Deadline date is invalid.');
  const r = t.recurrence;
  if (r) {
    if (r.type === 'once' && r.date && !isValidDate(r.date)) e.push('Date is invalid.');
    if (r.type !== 'once') {
      if (!isValidDate(r.start)) e.push('Start date is invalid.');
      if (r.until && (!isValidDate(r.until) || r.until < r.start)) e.push('End date must be after the start date.');
      if (r.type === 'weekdays' && !r.days.length) e.push('Choose at least one weekday.');
    }
  }
  return e;
}

/** Unfinished flexible tasks from a past date that may be carried forward (only with approval). */
export function carryForwardCandidates(templates: TaskTemplate[], occurrences: Map<string, TaskOccurrence>, fromDate: CivilDate): DayTask[] {
  return tasksForDate(templates, occurrences, fromDate).filter((d) => d.status === 'open' && d.template.recurrence.type === 'once');
}

export function daysUntil(today: CivilDate, date: CivilDate): number {
  return diffDays(today, date);
}
