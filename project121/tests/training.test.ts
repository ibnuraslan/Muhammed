import { describe, expect, it } from 'vitest';
import { EXERCISES } from '../src/content/exercises/exercises';
import { WORKOUTS } from '../src/content/workouts/templates';
import { DEFAULT_SCHEDULE } from '../src/content/schedules';
import { computeDay, minimumViableTemplate, secondaryTrackForDay } from '../src/domain/daily';
import { DEFAULT_PROGRAMME } from '../src/domain/programme';
import { buildSession, evaluateReadiness, levelFromCompleted, suggestProgression, trainingForDay, trainingLevel, type ExerciseLookup, type ReadinessInput } from '../src/domain/training';
import { templateToItems, solveDay } from '../src/domain/schedule';
import { defaultSingletons } from '../src/storage/defaults';
import type { Lesson, TrackId } from '../src/content/types';

const lookup: ExerciseLookup = (id) => EXERCISES.find((e) => e.id === id);
const strength = WORKOUTS.filter((w) => w.kind === 'strength');

describe('programme mapping', () => {
  it('Day 1 (a Friday) is a full-body session; rest days exist every week', () => {
    expect(trainingForDay(1, 3)).toMatchObject({ kind: 'strength', templateId: 'fb-a' });
    for (let w = 0; w < 17; w++) {
      const week = Array.from({ length: 7 }, (_, i) => trainingForDay(w * 7 + i + 1, 3));
      expect(week.filter((d) => d.kind === 'strength')).toHaveLength(3);
      expect(week.some((d) => d.kind === 'rest')).toBe(true);
      // never two strength days in a row in 3/week mode
      for (let i = 1; i < 7; i++) expect(week[i].kind === 'strength' && week[i - 1].kind === 'strength').toBe(false);
    }
  });
  it('alternates A/B and only uses 4/week from week 3', () => {
    expect(trainingForDay(3, 3).templateId).toBe('fb-b');
    expect(trainingForDay(1, 4).templateId).toBe('fb-a');
    expect(trainingForDay(15, 4).templateId).toBe('upper-a');
    const wk = Array.from({ length: 7 }, (_, i) => trainingForDay(15 + i, 4));
    expect(wk.filter((d) => d.kind === 'strength')).toHaveLength(4);
  });
  it('every one of the 121 days has a meaningful assignment', () => {
    for (let d = 1; d <= 121; d++) {
      const t = trainingForDay(d, 3);
      expect(['strength', 'posture', 'walk', 'rest']).toContain(t.kind);
      expect(t.label.length).toBeGreaterThan(0);
    }
  });
  it('level follows completed sessions, not the date', () => {
    expect(trainingLevel(5, 0, null)).toBe(1); // late date, no sessions → still level 1
    expect(trainingLevel(1, 50, null)).toBe(1); // early date caps level
    expect(trainingLevel(5, 50, 2)).toBe(2); // user hold
    expect(levelFromCompleted(14)).toBe(3);
  });
});

describe('session durations fit the schedule', () => {
  it.each([1, 2, 3, 4, 5])('every strength template ≤ 40 min at level %i and short ≤ 20 min', (level) => {
    for (const w of strength) {
      for (const idx of [0, 1, 3]) {
        const state = Object.fromEntries(w.main.map((s) => [s.key, idx]));
        const full = buildSession(w.id, 'recommended', level, state, lookup);
        expect(full.estMinutes, `${w.id} L${level}`).toBeLessThanOrEqual(40);
        if (level === 1) expect(full.estMinutes, `${w.id} phase-1`).toBeLessThanOrEqual(35);
        const short = buildSession(w.id, 'short', level, state, lookup);
        expect(short.estMinutes, `${w.id} short`).toBeLessThanOrEqual(20);
        expect(short.items.filter((i) => i.phase === 'main').length).toBeGreaterThanOrEqual(2);
      }
    }
  });
  it('recovery modules are short', () => {
    expect(buildSession('posture', 'recommended', 1, {}, lookup).estMinutes).toBeLessThanOrEqual(10);
    expect(buildSession('face', 'recommended', 1, {}, lookup).estMinutes).toBeLessThanOrEqual(6);
    expect(buildSession('walk', 'recommended', 1, {}, lookup).estMinutes).toBeLessThanOrEqual(22);
  });
  it('easy option regresses and recovery swaps to posture', () => {
    const easy = buildSession('fb-a', 'easy', 2, {}, lookup);
    expect(easy.items.find((i) => i.slotKey === 'push-horizontal')!.exerciseId).toBe('wall-pushup');
    expect(buildSession('fb-a', 'recovery', 2, {}, lookup).templateId).toBe('posture');
  });
  it('weekly movement balance includes push, pull, squat/lunge, hinge, trunk', () => {
    const patterns = new Set<string>();
    for (const id of ['fb-a', 'fb-b']) for (const it of buildSession(id, 'recommended', 1, {}, lookup).items) if (it.phase === 'main') patterns.add(EXERCISES.find((e) => e.id === it.exerciseId)!.pattern);
    for (const p of ['push', 'pull', 'squat', 'hinge', 'trunk']) expect(patterns.has(p as never), p).toBe(true);
  });
});

describe('readiness gate', () => {
  const base: ReadinessInput = { energy: 4, sleepHours: 7.5, pain: 'none', ill: false, redFlags: [], restrictionNotCleared: false, healthCheckPending: false };
  it('red flags stop exercise', () => {
    const r = evaluateReadiness({ ...base, redFlags: ['Chest pain, pressure or tightness'] }, 'strength');
    expect(r.stop).toBe(true);
    expect(r.allowed).toEqual(['rest']);
  });
  it('illness, sharp pain and uncleared restrictions only allow rest/recovery', () => {
    for (const r of [{ ...base, ill: true }, { ...base, pain: 'sharp' as const }, { ...base, restrictionNotCleared: true }]) {
      expect(evaluateReadiness(r, 'strength').allowed).not.toContain('recommended');
    }
  });
  it('a private health reminder removes the full session until marked assessed', () => {
    const r = evaluateReadiness({ ...base, healthCheckPending: true }, 'strength');
    expect(r.allowed).not.toContain('recommended');
    expect(r.recommended).toBe('easy');
  });
  it('low sleep recommends a short session but still allows the full one', () => {
    const r = evaluateReadiness({ ...base, sleepHours: 5 }, 'strength');
    expect(r.recommended).toBe('short');
    expect(r.allowed).toContain('recommended');
  });
  it('rest day is legitimate', () => {
    expect(evaluateReadiness(base, 'rest').recommended).toBe('rest');
  });
});

describe('progression', () => {
  const slot = WORKOUTS[0].main[1]; // push chain
  const rec = (date: string, reps: number, pain = false) => ({ date, exerciseId: slot.chain[1], plannedSets: 2, range: { min: 6, max: 12 }, sets: [{ reps, rir: 2 }, { reps, rir: 2 }], painFlag: pain });
  it('progresses only after two sessions at the top of the range', () => {
    expect(suggestProgression(slot, 1, [rec('2026-12-25', 12)], false).action).toBe('hold');
    const s = suggestProgression(slot, 1, [rec('2026-12-25', 12), rec('2026-12-27', 12)], false);
    expect(s.action).toBe('progress');
    expect(s.nextExerciseId).toBe(slot.chain[2]);
  });
  it('never progresses with health flags; regresses on pain', () => {
    expect(suggestProgression(slot, 1, [rec('2026-12-25', 12), rec('2026-12-27', 12)], true).action).toBe('hold');
    expect(suggestProgression(slot, 1, [rec('2026-12-25', 12, true)], false).action).toBe('regress');
  });
});

describe('daily composition', () => {
  const lessons = (n: number, track: TrackId): Lesson[] =>
    Array.from({ length: n }, (_, i) => ({ id: `${track}-${i + 1}`, track, week: 1, order: i + 1, level: 'starter', topic: 't', title: `L${i + 1}`, objective: 'o', minutes: 10, prerequisites: [], explanation: 'e', vocab: [], practice: [], speaking: { prompt: 'p', seconds: 30 }, realLife: 'r', reviewIds: [], source: 's', license: 'l', revision: 1 }));
  const lib = { en: lessons(5, 'en'), ar: lessons(5, 'ar'), ur: lessons(5, 'ur'), ru: lessons(5, 'ru'), zh: lessons(5, 'zh') };
  const kv = defaultSingletons();
  const day = (date: string, today = date) =>
    computeDay({ date, today, programme: DEFAULT_PROGRAMME, schedule: DEFAULT_SCHEDULE, settings: kv.settings, profile: kv.profile, tasks: [], occurrences: new Map(), sessions: [], attempts: [], lessons: lib });

  it('Day 1 has training, English and Arabic, and fits without conflicts', () => {
    const p = day('2026-12-25');
    expect(p.position).toMatchObject({ kind: 'day', day: 1 });
    expect(p.actions.map((a) => a.kind)).toEqual(expect.arrayContaining(['workout', 'lang-en', 'lang-ar']));
    expect(p.lessons.en?.id).toBe('en-1');
    expect(p.solution.conflicts).toEqual([]);
    expect(p.solution.unplaced).toEqual([]);
    expect(p.score.eligible).toBeGreaterThan(0);
    expect(p.score.completed).toBe(0);
  });
  it('a future day is planned but nothing is complete in advance', () => {
    const p = day('2027-01-10', '2026-12-25');
    expect(p.actions.every((a) => a.state !== 'done')).toBe(true);
    expect(p.lessons.en?.id).not.toBe('en-1'); // previews further along
  });
  it('rest day counts as success, not as missing', () => {
    const p = day('2026-12-31'); // day 7
    expect(p.training.kind).toBe('rest');
    expect(p.actions.find((a) => a.kind === 'workout')!.state).toBe('rest');
  });
  it('secondary languages join only from their start week and never overbook', () => {
    expect(secondaryTrackForDay(2, kv.settings, kv.profile)).toBeNull(); // week 1
    const wk5 = Array.from({ length: 7 }, (_, i) => secondaryTrackForDay(29 + i, kv.settings, kv.profile)).filter(Boolean);
    expect(wk5.every((t) => t === 'ur')).toBe(true);
    expect(wk5.length).toBeGreaterThanOrEqual(2);
    const wk10 = Array.from({ length: 7 }, (_, i) => secondaryTrackForDay(64 + i, kv.settings, kv.profile));
    expect(new Set(wk10.filter(Boolean))).toEqual(new Set(['ur', 'ru', 'zh']));
    for (let d = 1; d <= 121; d++) {
      const date = new Date(Date.UTC(2026, 11, 25 + d - 1)).toISOString().slice(0, 10);
      expect(day(date).solution.unplaced, date).toEqual([]);
    }
  });
  it('minimum viable day keeps anchors and fits', () => {
    const t = minimumViableTemplate(DEFAULT_SCHEDULE.templates[0]);
    const { anchors, items } = templateToItems(t);
    expect(anchors.find((a) => a.id === 'sleep')).toBeTruthy();
    expect(anchors.find((a) => a.id === 'office')).toBeTruthy();
    expect(items.filter((i) => i.activity?.startsWith('lang'))).toHaveLength(1);
    expect(solveDay(anchors, items).unplaced).toEqual([]);
  });
  it('final review date shows final, never wraps to day 1', () => {
    expect(day('2027-04-25').position.kind).toBe('final');
    expect(day('2027-05-10').position.kind).toBe('after');
  });
});
