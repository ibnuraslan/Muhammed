import { addDays, diffDays, type CivilDate } from './date';

export interface ProgrammeConfig {
  startDate: CivilDate;
  /** Number of daily programme dates (default 121). */
  days: number;
  timezone: string;
  /** Strength sessions per rolling 7 days once Phase 2 begins (3 or 4). */
  sessionsPerWeek: 3 | 4;
  /** Optional cap on training level (1–5) so difficulty never advances past it. */
  holdLevel: number | null;
  /** History of start-date changes (never rewrites completions). */
  startDateHistory: { from: CivilDate; to: CivilDate; changedAt: string }[];
}

export const DEFAULT_PROGRAMME: ProgrammeConfig = {
  startDate: '2026-12-25',
  days: 121,
  timezone: 'Asia/Riyadh',
  sessionsPerWeek: 3,
  holdLevel: null,
  startDateHistory: [],
};

export interface Phase {
  n: 1 | 2 | 3 | 4 | 5;
  name: string;
  weeks: [number, number];
  summary: string;
}

export const PHASES: Phase[] = [
  { n: 1, name: 'Foundation', weeks: [1, 2], summary: '3 non-consecutive full-body sessions, 20–35 min, 1–2 easy sets. Learn form, establish a submaximal baseline.' },
  { n: 2, name: 'Base development', weeks: [3, 5], summary: '3 full-body (or 4 upper/lower if recovering well), 25–40 min, usually 2–3 sets.' },
  { n: 3, name: 'Progressive build', weeks: [6, 9], summary: '3–4 sessions, 30–40 min. Add backpack load or a harder variation only after clean reps at the top of the range.' },
  { n: 4, name: 'Strength & skill', weeks: [10, 13], summary: '3–4 sessions. Tougher safe variants as earned, balanced push/pull/legs, careful logging.' },
  { n: 5, name: 'Consolidate', weeks: [14, 18], summary: 'Sustainable progression, easier week where needed, like-for-like comparisons, maintenance plan.' },
];

export type ProgrammePosition =
  | { kind: 'before'; daysUntil: number }
  | { kind: 'day'; day: number; week: number; phase: Phase; daysRemaining: number }
  | { kind: 'final'; day: number }
  | { kind: 'after'; daysAfter: number };

export function finalReviewDate(cfg: Pick<ProgrammeConfig, 'startDate' | 'days'>): CivilDate {
  return addDays(cfg.startDate, cfg.days);
}

export function lastProgrammeDate(cfg: Pick<ProgrammeConfig, 'startDate' | 'days'>): CivilDate {
  return addDays(cfg.startDate, cfg.days - 1);
}

export function dateForDay(cfg: Pick<ProgrammeConfig, 'startDate'>, day: number): CivilDate {
  return addDays(cfg.startDate, day - 1);
}

export function phaseForWeek(week: number): Phase {
  return PHASES.find((p) => week >= p.weeks[0] && week <= p.weeks[1]) ?? PHASES[PHASES.length - 1];
}

export function positionOf(cfg: Pick<ProgrammeConfig, 'startDate' | 'days'>, date: CivilDate): ProgrammePosition {
  const offset = diffDays(cfg.startDate, date);
  if (offset < 0) return { kind: 'before', daysUntil: -offset };
  if (offset < cfg.days) {
    const day = offset + 1;
    const week = Math.floor(offset / 7) + 1;
    return { kind: 'day', day, week, phase: phaseForWeek(week), daysRemaining: cfg.days - day };
  }
  if (offset === cfg.days) return { kind: 'final', day: cfg.days + 1 };
  return { kind: 'after', daysAfter: offset - cfg.days };
}

export function programmeDayNumber(cfg: Pick<ProgrammeConfig, 'startDate' | 'days'>, date: CivilDate): number | null {
  const p = positionOf(cfg, date);
  return p.kind === 'day' ? p.day : null;
}

/** Preview of a start-date change: how many logged dates fall outside the new range. Nothing is rewritten. */
export function previewStartChange(
  cfg: ProgrammeConfig,
  newStart: CivilDate,
  loggedDates: CivilDate[],
): { newEnd: CivilDate; newFinal: CivilDate; outside: number; shiftDays: number } {
  const next = { ...cfg, startDate: newStart };
  const end = lastProgrammeDate(next);
  const outside = loggedDates.filter((d) => d < newStart || d > end).length;
  return { newEnd: end, newFinal: finalReviewDate(next), outside, shiftDays: diffDays(cfg.startDate, newStart) };
}
