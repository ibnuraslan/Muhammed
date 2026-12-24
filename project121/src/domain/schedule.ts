/**
 * Deterministic daily time-capacity solver.
 *
 * - Fixed blocks (sleep, prayer/mosque, office, meals …) are anchors. They are
 *   never moved, shortened or overridden; overlaps between anchors are reported.
 * - Flexible items (study, workout, channel work, timed tasks) are placed by
 *   priority into free windows, preferring their preferred start time.
 * - If something does not fit, it is reported honestly with a reason and a
 *   suggestion. Sleep is never reduced to make room.
 *
 * Times are local wall-clock minutes 0–1440. A block whose end ≤ start
 * crosses midnight (e.g. sleep 21:15 → 05:00).
 */

import { formatHM, formatDuration } from './date';

export type BlockCategory =
  | 'sleep'
  | 'prayer'
  | 'office'
  | 'meal'
  | 'hygiene'
  | 'commute'
  | 'training'
  | 'language'
  | 'channel'
  | 'planning'
  | 'personal'
  | 'buffer'
  | 'recovery'
  | 'task';

export type ActivityKind =
  | 'workout'
  | 'lang-ar'
  | 'lang-en'
  | 'lang-secondary'
  | 'channel'
  | 'channel-check'
  | 'plan-tomorrow'
  | 'mobility'
  | 'grooming'
  | 'review';

export interface TemplateBlock {
  id: string;
  title: string;
  start: number;
  end: number;
  category: BlockCategory;
  /** Anchors are placed exactly as written. */
  fixed: boolean;
  /** Protected anchors are never suggested for change (sleep, prayer, office). */
  protected: boolean;
  activity?: ActivityKind;
  /** Allowed start window for flexible blocks (defaults to ±90 min around start). */
  window?: { earliest: number; latest: number };
  /** Smallest acceptable duration if the full length does not fit. */
  minDuration?: number;
  /** 1 = highest … 5 = lowest. Defaults: activities 2, tasks 3. */
  priority?: number;
}

export interface ScheduleTemplate {
  id: string;
  name: string;
  description: string;
  blocks: TemplateBlock[];
}

export interface FlexItem {
  id: string;
  title: string;
  duration: number;
  minDuration?: number;
  /** Preferred start (exact time for timed tasks). */
  preferredStart?: number;
  earliest: number;
  latest: number; // latest END minute
  priority: number;
  category: BlockCategory;
  activity?: ActivityKind;
  taskId?: string;
  /** If true, only the exact preferredStart is acceptable. */
  exact?: boolean;
}

export interface PlacedBlock {
  id: string;
  title: string;
  start: number;
  end: number; // may exceed 1440 for cross-midnight anchors (end = start + duration)
  duration: number;
  category: BlockCategory;
  fixed: boolean;
  protected: boolean;
  activity?: ActivityKind;
  taskId?: string;
  shortened?: boolean;
  priority: number;
}

export interface Unplaced {
  item: FlexItem;
  reason: string;
  suggestion: string;
}

export interface Conflict {
  a: string;
  b: string;
  message: string;
}

export interface DaySolution {
  blocks: PlacedBlock[];
  unplaced: Unplaced[];
  conflicts: Conflict[];
  freeMinutes: number;
  /** Minutes of flexible planned work placed (study, training, channel, tasks). */
  flexibleLoad: number;
  freeWindows: { start: number; end: number }[];
  overbooked: boolean;
}

type Seg = { start: number; end: number; id: string };

export function blockDuration(b: { start: number; end: number }): number {
  return b.end > b.start ? b.end - b.start : 1440 - b.start + b.end;
}

/** Split a possibly midnight-crossing interval into same-day segments. */
export function segmentsOf(start: number, end: number, id: string): Seg[] {
  if (end > start) return [{ start, end: Math.min(end, 1440), id }];
  if (end === start) return [];
  const out: Seg[] = [{ start, end: 1440, id }];
  if (end > 0) out.push({ start: 0, end, id });
  return out;
}

function overlaps(a: Seg, b: Seg): boolean {
  return a.start < b.end && b.start < a.end;
}

function freeWindowsFrom(occupied: Seg[]): { start: number; end: number }[] {
  const sorted = [...occupied].sort((x, y) => x.start - y.start);
  const out: { start: number; end: number }[] = [];
  let cursor = 0;
  for (const s of sorted) {
    if (s.start > cursor) out.push({ start: cursor, end: s.start });
    cursor = Math.max(cursor, s.end);
  }
  if (cursor < 1440) out.push({ start: cursor, end: 1440 });
  return out;
}

function fits(start: number, dur: number, occupied: Seg[]): boolean {
  if (start < 0 || start + dur > 1440) return false;
  const seg = { start, end: start + dur, id: '' };
  return !occupied.some((o) => overlaps(o, seg));
}

/** Earliest start ≥ earliest such that [start, start+dur) is free and ends ≤ latest. */
function findSlot(item: { earliest: number; latest: number }, dur: number, occupied: Seg[], preferred?: number): number | null {
  if (preferred !== undefined && preferred >= item.earliest && preferred + dur <= item.latest && fits(preferred, dur, occupied)) {
    return preferred;
  }
  const windows = freeWindowsFrom(occupied);
  // Search candidate starts closest to the preferred time first (deterministic).
  const candidates: number[] = [];
  for (const w of windows) {
    const s = Math.max(w.start, item.earliest);
    const latestStart = Math.min(w.end, item.latest) - dur;
    if (latestStart >= s) {
      candidates.push(s);
      if (preferred !== undefined && preferred > s && preferred < latestStart) candidates.push(preferred);
      if (latestStart !== s) candidates.push(latestStart);
    }
  }
  if (!candidates.length) return null;
  if (preferred === undefined) return Math.min(...candidates);
  candidates.sort((a, b) => Math.abs(a - preferred) - Math.abs(b - preferred) || a - b);
  return candidates[0];
}

function largestGap(item: { earliest: number; latest: number }, occupied: Seg[]): { start: number; len: number } {
  let best = { start: item.earliest, len: 0 };
  for (const w of freeWindowsFrom(occupied)) {
    const s = Math.max(w.start, item.earliest);
    const e = Math.min(w.end, item.latest);
    if (e - s > best.len) best = { start: s, len: e - s };
  }
  return best;
}

export function templateToItems(template: ScheduleTemplate): { anchors: TemplateBlock[]; items: FlexItem[] } {
  const anchors: TemplateBlock[] = [];
  const items: FlexItem[] = [];
  for (const b of template.blocks) {
    if (b.fixed) {
      anchors.push(b);
      continue;
    }
    const duration = blockDuration(b);
    const earliest = b.window?.earliest ?? Math.max(0, b.start - 90);
    const latestEnd = b.window ? b.window.latest + duration : Math.min(1440, b.start + duration + 90);
    items.push({
      id: b.id,
      title: b.title,
      duration,
      minDuration: b.minDuration,
      preferredStart: b.start,
      earliest,
      latest: Math.min(1440, latestEnd),
      priority: b.priority ?? 2,
      category: b.category,
      activity: b.activity,
    });
  }
  return { anchors, items };
}

export function solveDay(anchors: TemplateBlock[], items: FlexItem[]): DaySolution {
  const conflicts: Conflict[] = [];
  const occupied: Seg[] = [];
  const blocks: PlacedBlock[] = [];

  const sortedAnchors = [...anchors].sort((a, b) => a.start - b.start || a.id.localeCompare(b.id));
  for (const a of sortedAnchors) {
    const segs = segmentsOf(a.start, a.end, a.id);
    for (const s of segs) {
      for (const o of occupied) {
        if (overlaps(s, o) && o.id !== a.id) {
          const other = sortedAnchors.find((x) => x.id === o.id);
          const msg = `"${a.title}" overlaps "${other?.title ?? o.id}" (${formatHM(Math.max(s.start, o.start))}–${formatHM(Math.min(s.end, o.end))}).`;
          if (!conflicts.some((c) => (c.a === a.id && c.b === o.id) || (c.a === o.id && c.b === a.id))) {
            conflicts.push({ a: o.id, b: a.id, message: msg });
          }
        }
      }
    }
    occupied.push(...segs);
    const duration = blockDuration(a);
    blocks.push({
      id: a.id,
      title: a.title,
      start: a.start,
      end: a.start + duration,
      duration,
      category: a.category,
      fixed: true,
      protected: a.protected,
      activity: a.activity,
      priority: 0,
    });
  }

  const order = [...items].sort(
    (a, b) =>
      a.priority - b.priority ||
      Number(!!b.exact) - Number(!!a.exact) ||
      a.latest - a.earliest - a.duration - (b.latest - b.earliest - b.duration) ||
      a.id.localeCompare(b.id),
  );

  const unplaced: Unplaced[] = [];
  const placedFlex: PlacedBlock[] = [];
  for (const it of order) {
    let start: number | null;
    let dur = it.duration;
    let shortened = false;
    if (it.exact && it.preferredStart !== undefined) {
      start = fits(it.preferredStart, dur, occupied) && it.preferredStart + dur <= 1440 ? it.preferredStart : null;
    } else {
      start = findSlot(it, dur, occupied, it.preferredStart);
      if (start === null && it.minDuration && it.minDuration < dur) {
        const gap = largestGap(it, occupied);
        if (gap.len >= it.minDuration) {
          dur = Math.min(gap.len, dur);
          start = findSlot(it, dur, occupied, it.preferredStart);
          shortened = start !== null;
        }
      }
    }
    if (start === null) {
      const gap = largestGap(it, occupied);
      const window = `${formatHM(it.earliest)}–${formatHM(it.latest)}`;
      let suggestion: string;
      const blocker = placedFlex
        .filter((p) => p.priority >= it.priority && p.duration + gap.len >= dur)
        .sort((a, b) => b.priority - a.priority || b.duration - a.duration)[0];
      if (it.exact) {
        suggestion = 'Choose a different time, or move the overlapping flexible item.';
      } else if (gap.len >= 5) {
        suggestion = `Shorten to ${formatDuration(gap.len)} at ${formatHM(gap.start)}, or defer to another day.`;
      } else if (blocker) {
        suggestion = `Move or shorten "${blocker.title}", or defer this to a day with more free time.`;
      } else {
        suggestion = 'Defer to a day off or a lighter day. Sleep, prayer and office time are not reduced.';
      }
      unplaced.push({
        item: it,
        reason: it.exact
          ? `${formatHM(it.preferredStart ?? 0)} overlaps another block.`
          : `Needs ${formatDuration(it.duration)} but the largest free gap in ${window} is ${formatDuration(gap.len)}.`,
        suggestion,
      });
      continue;
    }
    occupied.push({ start, end: start + dur, id: it.id });
    const pb: PlacedBlock = {
      id: it.id,
      title: it.title,
      start,
      end: start + dur,
      duration: dur,
      category: it.category,
      fixed: false,
      protected: false,
      activity: it.activity,
      taskId: it.taskId,
      shortened,
      priority: it.priority,
    };
    placedFlex.push(pb);
    blocks.push(pb);
  }

  blocks.sort((a, b) => a.start - b.start || a.id.localeCompare(b.id));
  const freeWindows = freeWindowsFrom(occupied);
  const freeMinutes = freeWindows.reduce((s, w) => s + (w.end - w.start), 0);
  const flexibleLoad = placedFlex.reduce((s, b) => s + b.duration, 0);
  return { blocks, unplaced, conflicts, freeMinutes, flexibleLoad, freeWindows, overbooked: unplaced.length > 0 };
}

/** Validate a template for the editor: anchors must not overlap and times must be sane. */
export function validateTemplate(t: ScheduleTemplate): string[] {
  const errors: string[] = [];
  const seen = new Set<string>();
  for (const b of t.blocks) {
    if (!b.title.trim()) errors.push('Every block needs a title.');
    if (seen.has(b.id)) errors.push(`Duplicate block id ${b.id}.`);
    seen.add(b.id);
    if (b.start < 0 || b.start >= 1440 || b.end < 0 || b.end > 1440) errors.push(`"${b.title}" has an invalid time.`);
    if (b.start === b.end) errors.push(`"${b.title}" has zero length.`);
  }
  const { anchors, items } = templateToItems(t);
  const sol = solveDay(anchors, items);
  for (const c of sol.conflicts) errors.push(c.message);
  for (const u of sol.unplaced) errors.push(`"${u.item.title}" does not fit: ${u.reason}`);
  return errors;
}

export function blockAt(blocks: PlacedBlock[], minute: number): PlacedBlock | undefined {
  return blocks.find((b) => {
    if (b.end <= 1440) return minute >= b.start && minute < b.end;
    return minute >= b.start || minute < b.end - 1440;
  });
}

export function nextBlockAfter(blocks: PlacedBlock[], minute: number): PlacedBlock | undefined {
  return blocks.filter((b) => b.start > minute).sort((a, b) => a.start - b.start)[0];
}

export type DayPart = 'early' | 'morning' | 'office' | 'afternoon' | 'evening' | 'night';
export function dayPartOf(minute: number): DayPart {
  if (minute < 300) return 'night';
  if (minute < 420) return 'early';
  if (minute < 720) return 'morning';
  if (minute < 960) return 'office';
  if (minute < 1080) return 'afternoon';
  if (minute < 1290) return 'evening';
  return 'night';
}
