/**
 * Composes everything planned for one civil date: schedule template,
 * time-capacity solution, programme actions (training, languages, channel,
 * planning) and user tasks, plus the daily completion score.
 * Pure: takes plain data, returns plain data.
 */

import type { Lesson, TrackId } from '../content/types';
import type { ScheduleConfig } from '../content/schedules';
import { TRACK_GOAL } from '../content/languages/meta';
import { diffDays, todayIn, weekday, type CivilDate } from './date';
import { positionOf, type ProgrammeConfig, type ProgrammePosition } from './programme';
import { solveDay, templateToItems, type DaySolution, type FlexItem, type ScheduleTemplate, type TemplateBlock } from './schedule';
import { scoreDay, type ActionState, type DayScore } from './scoring';
import { tasksForDate, type DayTask, type TaskOccurrence, type TaskTemplate } from './tasks';
import { trainingForDay, trainingLevel, type DayTraining } from './training';
import type { AppSettings, LessonAttempt, UserProfile, WorkoutLog } from '../storage/schema';

export type ActionKind = 'workout' | 'lang-en' | 'lang-ar' | 'lang-sec' | 'channel' | 'channel-check' | 'plan' | 'task';

export interface DayAction {
  id: string; // occurrence key, e.g. 'sys:workout@2026-12-25' or task key
  kind: ActionKind;
  title: string;
  detail?: string;
  durationMin: number | null;
  time: number | null;
  state: ActionState;
  planned: boolean;
  route: string;
  category: string;
  track?: TrackId;
  lessonId?: string;
  task?: DayTask;
}

export interface DayPlan {
  date: CivilDate;
  position: ProgrammePosition;
  template: ScheduleTemplate;
  minimumViable: boolean;
  solution: DaySolution;
  training: DayTraining & { level: number };
  lessons: Partial<Record<TrackId, Lesson>>;
  secondaryTrack: TrackId | null;
  secondaryNote: string | null;
  actions: DayAction[];
  tasks: DayTask[];
  score: DayScore;
}

export interface DayInputs {
  date: CivilDate;
  today: CivilDate;
  programme: ProgrammeConfig;
  schedule: ScheduleConfig;
  settings: AppSettings;
  profile: UserProfile;
  tasks: TaskTemplate[];
  occurrences: Map<string, TaskOccurrence>;
  sessions: WorkoutLog[];
  attempts: LessonAttempt[];
  lessons: Record<TrackId, Lesson[]>;
}

export const MVD_SUFFIX = '#mvd';

export function templateForDate(schedule: ScheduleConfig, date: CivilDate): { template: ScheduleTemplate; minimumViable: boolean } {
  const override = schedule.overrides[date];
  const mvd = !!override?.endsWith(MVD_SUFFIX);
  const id = (mvd ? override!.slice(0, -MVD_SUFFIX.length) : override) || schedule.weekdayMap[weekday(date)] || schedule.templates[0]?.id;
  const base = schedule.templates.find((t) => t.id === id) ?? schedule.templates[0];
  return { template: mvd ? minimumViableTemplate(base) : base, minimumViable: mvd };
}

/**
 * Minimum viable day: keep every anchor (sleep, meals, prayer, office); one
 * short language action; optional gentle mobility; one channel check.
 */
export function minimumViableTemplate(t: ScheduleTemplate): ScheduleTemplate {
  const blocks: TemplateBlock[] = [];
  let lang = false, channel = false;
  for (const b of t.blocks) {
    if (b.fixed) blocks.push(b);
    else if (!lang && (b.activity === 'lang-ar' || b.activity === 'lang-en')) {
      lang = true;
      blocks.push({ ...b, title: 'One short language action', end: (b.start + 10) % 1440, minDuration: 5, priority: 2 });
    } else if (b.activity === 'workout' || b.activity === 'mobility') {
      blocks.push({ ...b, title: 'Optional gentle mobility (only if appropriate)', activity: 'mobility', end: (b.start + 10) % 1440, priority: 5 });
    } else if (!channel && (b.activity === 'channel' || b.activity === 'channel-check')) {
      channel = true;
      blocks.push({ ...b, title: 'One priority channel check', activity: 'channel-check', end: (b.start + 10) % 1440, minDuration: 5, priority: 4 });
    }
  }
  return { ...t, id: `${t.id}${MVD_SUFFIX}`, name: `${t.name} · minimum viable day`, blocks };
}

function goalEnabled(profile: UserProfile, id: string): boolean {
  const g = profile.goals.find((x) => x.id === id);
  return g ? g.enabled : true;
}

export function trackActive(settings: AppSettings, profile: UserProfile, track: TrackId): boolean {
  return !settings.langPaused.includes(track) && goalEnabled(profile, TRACK_GOAL[track]);
}

/** Lessons completed per track (any date), by lesson id. */
export function completedLessonIds(attempts: LessonAttempt[]): Set<string> {
  return new Set(attempts.filter((a) => a.completedAt).map((a) => a.lessonId));
}

/** The next lesson in sequence for a track (first not yet completed), optionally skipping `ahead` lessons for future-date previews. */
export function nextLesson(lessons: Lesson[], done: Set<string>, ahead = 0): Lesson | undefined {
  const remaining = lessons.filter((l) => !done.has(l.id));
  return remaining[Math.min(ahead, remaining.length - 1)];
}

const SECONDARY_PATTERN: TrackId[] = ['ur', 'ru', 'ur', 'zh'];
const SECONDARY_POSITIONS_EARLY = new Set([1, 3, 5]); // ~3 per week while only Urdu is active
const SECONDARY_POSITIONS_LATE = new Set([1, 2, 4, 5]);

export function secondaryTrackForDay(day: number, settings: AppSettings, profile: UserProfile): TrackId | null {
  const week = Math.floor((day - 1) / 7) + 1;
  const active = (['ur', 'ru', 'zh'] as TrackId[]).filter((t) => trackActive(settings, profile, t) && week >= (settings.langStartWeek[t] ?? 99));
  if (!active.length) return null;
  const pos = (day - 1) % 7;
  const positions = active.length === 1 ? SECONDARY_POSITIONS_EARLY : SECONDARY_POSITIONS_LATE;
  if (!positions.has(pos)) return null;
  // Count secondary slots before this day to rotate deterministically.
  let n = 0;
  for (let d = 1; d < day; d++) if (positions.has((d - 1) % 7)) n++;
  const pattern = SECONDARY_PATTERN.filter((t) => active.includes(t));
  return pattern.length ? pattern[n % pattern.length] : active[n % active.length];
}

function sysKey(kind: string, date: CivilDate): string {
  return `sys:${kind}@${date}`;
}

export function computeDay(inp: DayInputs): DayPlan {
  const { date, programme, schedule, settings, profile } = inp;
  const position = positionOf(programme, date);
  const { template, minimumViable } = templateForDate(schedule, date);
  const { anchors, items } = templateToItems(template);

  // Training
  const day = position.kind === 'day' ? position.day : null;
  const completedStrength = inp.sessions.filter((s) => s.status === 'done' && s.option !== 'recovery' && s.date < date && isStrength(s.templateId)).length;
  const phaseN = position.kind === 'day' ? position.phase.n : position.kind === 'before' ? 1 : 5;
  const baseTraining: DayTraining = day ? trainingForDay(day, programme.sessionsPerWeek) : { kind: 'rest', templateId: null, label: position.kind === 'before' ? 'Programme not started' : 'Programme complete' };
  const training = { ...baseTraining, level: trainingLevel(phaseN, completedStrength, programme.holdLevel) };

  // Languages
  const done = completedLessonIds(inp.attempts);
  const lessons: Partial<Record<TrackId, Lesson>> = {};
  const aheadDays = date > inp.today ? Math.max(0, studyOffset(inp.today, date)) : 0;
  const pickLesson = (track: TrackId): Lesson | undefined => {
    const doneThatDay = inp.attempts.find((a) => a.track === track && a.date === date && a.completedAt);
    if (doneThatDay) return inp.lessons[track].find((l) => l.id === doneThatDay.lessonId);
    if (date < inp.today) return undefined;
    return nextLesson(inp.lessons[track], done, aheadDays);
  };
  for (const t of ['en', 'ar'] as TrackId[]) if (trackActive(settings, profile, t)) {
    const l = pickLesson(t);
    if (l) lessons[t] = l;
  }
  let secondaryTrack = day ? secondaryTrackForDay(day, settings, profile) : null;
  let secondaryNote: string | null = null;

  // Remove template activity blocks for disabled goals / tracks / rest days.
  const filteredItems = items.filter((it) => {
    if (it.activity === 'lang-en') return !!lessons.en || trackActive(settings, profile, 'en');
    if (it.activity === 'lang-ar') return !!lessons.ar || trackActive(settings, profile, 'ar');
    if (it.activity === 'lang-secondary') return !!secondaryTrack;
    if (it.activity === 'channel' || it.activity === 'channel-check') return goalEnabled(profile, 'work');
    if (it.activity === 'workout') return training.kind !== 'rest' || minimumViable;
    return true;
  });
  // Rest day: keep the slot as free time rather than a training block.
  // Secondary language: add a flexible item only if the template has no slot for it and it fits.
  const extra: FlexItem[] = [];
  if (secondaryTrack && !filteredItems.some((i) => i.activity === 'lang-secondary')) {
    extra.push({ id: 'secondary', title: 'Secondary language (rotation)', duration: 10, earliest: 6 * 60, latest: 21 * 60, priority: 4, category: 'language', activity: 'lang-secondary' });
  }
  // Timed / sized user tasks join the capacity solver.
  const dayTasks = tasksForDate(inp.tasks, inp.occurrences, date);
  for (const t of dayTasks) {
    if (t.status === 'skipped') continue;
    if (t.durationMin && t.durationMin > 0) {
      extra.push({
        id: `task:${t.key}`,
        title: t.title,
        duration: t.durationMin,
        preferredStart: t.time ?? undefined,
        exact: t.time !== null,
        earliest: t.time ?? 0,
        latest: t.time !== null ? Math.min(1440, t.time + t.durationMin) : 1440,
        priority: t.template.priority + 1,
        category: 'task',
        taskId: t.key,
      });
    }
  }
  let solution = solveDay(anchors, [...filteredItems, ...extra]);
  if (secondaryTrack && solution.unplaced.some((u) => u.item.activity === 'lang-secondary')) {
    // Optional rotation never overbooks the day: drop it and say so.
    secondaryNote = `No free time today for ${secondaryTrack.toUpperCase()} — it rotates to the next available day.`;
    secondaryTrack = null;
    solution = solveDay(anchors, [...filteredItems, ...extra].filter((i) => i.activity !== 'lang-secondary'));
  }
  if (secondaryTrack) {
    const l = pickLesson(secondaryTrack);
    if (l) lessons[secondaryTrack] = l;
    else secondaryTrack = null;
  }

  // Actions
  const occ = inp.occurrences;
  const actions: DayAction[] = [];
  const blockFor = (activity: string) => solution.blocks.find((b) => b.activity === activity);
  const stateFor = (key: string, autoDone: boolean): ActionState => {
    const o = occ.get(key);
    if (o?.status === 'skipped') return 'excused';
    if (autoDone || o?.completedAt) return 'done';
    return 'open';
  };

  if (training.kind !== 'rest' || minimumViable) {
    const key = sysKey('workout', date);
    const b = blockFor('workout') ?? blockFor('mobility');
    // Only a session for today's planned template (or the recovery option chosen at the readiness gate) completes it;
    // an optional module (e.g. Face & Grooming) does not.
    const sessionDone = inp.sessions.some(
      (s) => s.date === date && s.status === 'done' && (s.templateId === training.templateId || s.option === 'recovery' || minimumViable),
    );
    const restChosen = occ.get(key)?.skipReason === 'rest-readiness';
    actions.push({
      id: key,
      kind: 'workout',
      title: minimumViable ? 'Optional gentle mobility' : training.label,
      detail: training.kind === 'strength' ? `Level ${training.level}` : undefined,
      durationMin: b?.duration ?? null,
      time: b?.start ?? null,
      state: restChosen ? 'rest' : stateFor(key, sessionDone),
      planned: !minimumViable,
      route: '#/train',
      category: 'training',
    });
  } else if (day) {
    actions.push({ id: sysKey('workout', date), kind: 'workout', title: 'Rest day', detail: 'Rest is part of the plan', durationMin: null, time: null, state: 'rest', planned: true, route: '#/train', category: 'training' });
  }

  const langAction = (track: TrackId, kind: ActionKind, activity: string) => {
    const l = lessons[track];
    if (!l) return;
    const b = blockFor(activity);
    if (!b && kind !== 'lang-sec') {
      // Template had no slot for this language today (e.g. travel day) — show as optional, unscored.
    }
    const key = sysKey(kind === 'lang-sec' ? `lang-${track}` : kind, date);
    const doneToday = inp.attempts.some((a) => a.track === track && a.date === date && a.completedAt);
    actions.push({
      id: key,
      kind,
      title: `${track === 'en' ? 'English' : track === 'ar' ? 'Arabic' : track === 'ur' ? 'Urdu' : track === 'ru' ? 'Russian' : 'Mandarin'}: ${l.title}`,
      detail: `Lesson ${l.order} · ${l.minutes} min`,
      durationMin: b?.duration ?? l.minutes,
      time: b?.start ?? null,
      state: stateFor(key, doneToday),
      planned: !!b,
      route: `#/learn/lesson/${l.id}`,
      category: 'language',
      track,
      lessonId: l.id,
    });
  };
  if (day || date >= inp.today) {
    langAction('ar', 'lang-ar', 'lang-ar');
    langAction('en', 'lang-en', 'lang-en');
    if (secondaryTrack) langAction(secondaryTrack, 'lang-sec', 'lang-secondary');
  }

  if (goalEnabled(profile, 'work')) {
    const ch = blockFor('channel');
    if (ch) {
      const key = sysKey('channel', date);
      actions.push({ id: key, kind: 'channel', title: ch.title, durationMin: ch.duration, time: ch.start, state: stateFor(key, false), planned: true, route: '#/plan/channels', category: 'channel' });
    }
    const chk = blockFor('channel-check');
    if (chk) {
      const key = sysKey('channel-check', date);
      actions.push({ id: key, kind: 'channel-check', title: chk.title, durationMin: chk.duration, time: chk.start, state: stateFor(key, false), planned: !minimumViable, route: '#/plan/channels', category: 'channel' });
    }
  }
  const plan = blockFor('plan-tomorrow') ?? blockFor('review');
  if (plan) {
    const key = sysKey('plan', date);
    actions.push({ id: key, kind: 'plan', title: plan.title, durationMin: plan.duration, time: plan.start, state: stateFor(key, false), planned: true, route: '#/today/review', category: 'planning' });
  }

  for (const t of dayTasks) {
    const createdLocal = todayIn(programme.timezone, new Date(t.template.createdAt));
    actions.push({
      id: t.key,
      kind: 'task',
      title: t.title,
      durationMin: t.durationMin,
      time: t.time,
      state: t.status === 'done' ? 'done' : t.status === 'skipped' ? 'excused' : 'open',
      planned: createdLocal < date || t.template.recurrence.type !== 'once',
      route: `#/plan/tasks?task=${encodeURIComponent(t.template.id)}`,
      category: t.template.category,
      task: t,
    });
  }

  actions.sort((a, b) => (a.time ?? 2000) - (b.time ?? 2000));
  const score = scoreDay(actions.map((a) => ({ id: a.id, planned: a.planned, state: a.state })));
  return { date, position, template, minimumViable, solution, training, lessons, secondaryTrack, secondaryNote, actions, tasks: dayTasks, score };
}

function studyOffset(today: CivilDate, date: CivilDate): number {
  // One lesson per study day; a future-date preview assumes each day ahead completes its lesson.
  return diffDays(today, date);
}

export function isStrength(templateId: string): boolean {
  return ['fb-a', 'fb-b', 'upper-a', 'upper-b', 'lower-a', 'lower-b'].includes(templateId);
}
