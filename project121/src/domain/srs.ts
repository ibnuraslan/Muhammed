/**
 * Simple documented spaced-repetition schedule (a reduced SM-2 variant).
 *
 * - New card: Again → 0 days (stays in today's session), Hard → 1, Good → 1, Easy → 3.
 * - Review card: interval × factor where Hard = ×1.2, Good = ×ease, Easy = ×ease×1.3.
 *   Again resets the interval to 1 day and lowers ease by 0.2 (min 1.3).
 * - Ease starts at 2.5; Hard lowers it by 0.15, Easy raises it by 0.15 (max 3.0).
 * - Intervals are capped at 120 days (the programme length).
 * - Due queues are capped per session; overdue cards are ordered by how
 *   overdue they are, so the queue is finite and never grows unbounded.
 */

import { addDays, diffDays, type CivilDate } from './date';

export type Grade = 'again' | 'hard' | 'good' | 'easy';

export interface ReviewState {
  id: string; // card id = vocab id
  track: string;
  due: CivilDate;
  interval: number;
  ease: number;
  reps: number;
  lapses: number;
  lastReviewed: CivilDate | null;
}

export function newReviewState(id: string, track: string, today: CivilDate): ReviewState {
  return { id, track, due: today, interval: 0, ease: 2.5, reps: 0, lapses: 0, lastReviewed: null };
}

export function review(s: ReviewState, grade: Grade, today: CivilDate): ReviewState {
  let { interval, ease, lapses } = s;
  const reps = s.reps + 1;
  if (grade === 'again') {
    lapses += s.reps > 0 ? 1 : 0;
    ease = Math.max(1.3, ease - 0.2);
    interval = s.reps === 0 ? 0 : 1;
  } else if (s.reps === 0 || interval === 0) {
    interval = grade === 'easy' ? 3 : 1;
    if (grade === 'hard') ease = Math.max(1.3, ease - 0.15);
    if (grade === 'easy') ease = Math.min(3, ease + 0.15);
  } else {
    if (grade === 'hard') {
      ease = Math.max(1.3, ease - 0.15);
      interval = Math.max(interval + 1, Math.round(interval * 1.2));
    } else if (grade === 'good') {
      interval = Math.max(interval + 1, Math.round(interval * ease));
    } else {
      ease = Math.min(3, ease + 0.15);
      interval = Math.max(interval + 2, Math.round(interval * ease * 1.3));
    }
  }
  interval = Math.min(120, interval);
  return { ...s, interval, ease: Math.round(ease * 100) / 100, reps, lapses, lastReviewed: today, due: addDays(today, interval) };
}

export function dueCards(states: ReviewState[], today: CivilDate, cap = 20, track?: string): ReviewState[] {
  return states
    .filter((s) => s.due <= today && (!track || s.track === track))
    .sort((a, b) => diffDays(b.due, a.due) * -1 || a.id.localeCompare(b.id))
    .sort((a, b) => a.due.localeCompare(b.due) || a.id.localeCompare(b.id))
    .slice(0, cap);
}

export function dueCount(states: ReviewState[], today: CivilDate, track?: string): number {
  return states.filter((s) => s.due <= today && (!track || s.track === track)).length;
}
