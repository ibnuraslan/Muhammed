/**
 * Content validator: rejects missing IDs, empty objectives, invalid references,
 * missing correct answers and duplicate content IDs across all bundled content.
 */
import { describe, expect, it } from 'vitest';
import { EXERCISES } from '../src/content/exercises/exercises';
import { POSES } from '../src/content/exercises/poses';
import { LESSONS_BY_TRACK } from '../src/content/languages';
import { FOODS, PREP_CARDS } from '../src/content/food/foods';
import { SOURCES } from '../src/content/sources/sources';
import { referencedExerciseIds, WORKOUTS } from '../src/content/workouts/templates';
import type { Lesson, TrackId } from '../src/content/types';

const SCRIPT: Record<TrackId, RegExp | null> = {
  en: null,
  ar: /[\u0600-\u06FF]/,
  ur: /[\u0600-\u06FF]/,
  ru: /[\u0400-\u04FF]/,
  zh: /[\u4E00-\u9FFF]/,
};

function nonEmpty(s: unknown): boolean {
  return typeof s === 'string' && s.trim().length > 0;
}

export function validateLessons(track: TrackId, lessons: Lesson[], globalIds: Set<string>): string[] {
  const errors: string[] = [];
  const ids = new Set<string>();
  const vocabSeen = new Set<string>();
  lessons.forEach((l, i) => {
    const where = `${track}:${l.id ?? i}`;
    if (!nonEmpty(l.id)) errors.push(`${where}: missing id`);
    if (globalIds.has(l.id)) errors.push(`${where}: duplicate id`);
    globalIds.add(l.id);
    ids.add(l.id);
    if (l.track !== track) errors.push(`${where}: wrong track`);
    if (l.order !== i + 1) errors.push(`${where}: order ${l.order} should be ${i + 1}`);
    for (const f of ['title', 'objective', 'explanation', 'topic', 'realLife', 'source', 'license'] as const) if (!nonEmpty(l[f])) errors.push(`${where}: empty ${f}`);
    if (!nonEmpty(l.speaking?.prompt) || !(l.speaking.seconds > 0)) errors.push(`${where}: speaking prompt missing`);
    if (l.minutes < 3 || l.minutes > 30) errors.push(`${where}: minutes out of range`);
    if (l.vocab.length < 3) errors.push(`${where}: fewer than 3 vocab items`);
    if (l.practice.length < 2) errors.push(`${where}: fewer than 2 practice items`);
    for (const p of l.prerequisites) if (!ids.has(p)) errors.push(`${where}: prerequisite ${p} not an earlier lesson`);
    for (const r of l.reviewIds) if (!vocabSeen.has(r)) errors.push(`${where}: reviewId ${r} is not earlier vocab`);
    for (const v of l.vocab) {
      if (!nonEmpty(v.id) || globalIds.has(v.id)) errors.push(`${where}: vocab id missing/duplicate ${v.id}`);
      globalIds.add(v.id);
      if (!nonEmpty(v.target) || !nonEmpty(v.meaning)) errors.push(`${where}: vocab ${v.id} empty`);
      const re = SCRIPT[track];
      if (re && !re.test(v.target)) errors.push(`${where}: vocab ${v.id} lacks ${track} script`);
      if (track !== 'en' && !nonEmpty(v.translit)) errors.push(`${where}: vocab ${v.id} missing transliteration`);
    }
    for (const v of l.vocab) vocabSeen.add(v.id);
    for (const p of l.practice) {
      if (!nonEmpty(p.id) || globalIds.has(p.id)) errors.push(`${where}: practice id missing/duplicate ${p.id}`);
      globalIds.add(p.id);
      if (!nonEmpty(p.prompt)) errors.push(`${where}: practice ${p.id} empty prompt`);
      if (p.kind === 'mcq' && (p.answerIndex < 0 || p.answerIndex >= p.options.length || p.options.length < 2)) errors.push(`${where}: mcq ${p.id} bad answer`);
      if (p.kind === 'typed' && (!p.answers.length || p.answers.some((a) => !nonEmpty(a)))) errors.push(`${where}: typed ${p.id} has no answer`);
      if (p.kind === 'match' && (p.pairs.length < 2 || p.pairs.some((x) => !nonEmpty(x.left) || !nonEmpty(x.right)))) errors.push(`${where}: match ${p.id} invalid`);
      if (p.kind === 'match' && new Set(p.pairs.map((x) => x.right)).size !== p.pairs.length) errors.push(`${where}: match ${p.id} duplicate answers`);
      if (p.kind === 'selfcheck' && !nonEmpty(p.modelAnswer)) errors.push(`${where}: selfcheck ${p.id} no model answer`);
    }
    if (l.roleplay) {
      const nodeIds = new Set(l.roleplay.map((n) => n.id));
      for (const n of l.roleplay) {
        if (!n.choices.length) errors.push(`${where}: roleplay ${n.id} has no choices`);
        if (!n.choices.some((c) => c.ok)) errors.push(`${where}: roleplay ${n.id} has no correct choice`);
        for (const c of n.choices) if (c.next !== null && !nodeIds.has(c.next)) errors.push(`${where}: roleplay next ${c.next} unresolved`);
      }
    }
    if (track === 'en' && (!l.english || l.english.examples.length < 3 || !nonEmpty(l.english.readAloud) || !nonEmpty(l.english.rewrite.sample))) errors.push(`${where}: English extras incomplete`);
  });
  return errors;
}

describe('language content', () => {
  const globalIds = new Set<string>();
  it.each(['en', 'ar', 'ur', 'ru', 'zh'] as TrackId[])('%s lessons are valid', (track) => {
    const lessons = LESSONS_BY_TRACK[track];
    expect(lessons.length).toBeGreaterThanOrEqual(track === 'en' || track === 'ar' ? 80 : 20);
    expect(validateLessons(track, lessons, globalIds)).toEqual([]);
  });
  it('English and Arabic cover all 17 weeks with a Day 1 lesson', () => {
    for (const t of ['en', 'ar'] as const) {
      const weeks = new Set(LESSONS_BY_TRACK[t].map((l) => l.week));
      for (let w = 1; w <= 17; w++) expect(weeks.has(w), `${t} week ${w}`).toBe(true);
      expect(LESSONS_BY_TRACK[t][0].week).toBe(1);
    }
  });
  it('validator rejects broken content', () => {
    const good = LESSONS_BY_TRACK.ur[0];
    const bad: Lesson = { ...good, objective: '', practice: [{ kind: 'mcq', id: 'x1', prompt: 'q', options: ['a'], answerIndex: 3 }, { kind: 'typed', id: 'x1', prompt: 'q', answers: [] }], reviewIds: ['nope'] };
    const errs = validateLessons('ur', [bad], new Set());
    expect(errs.some((e) => e.includes('empty objective'))).toBe(true);
    expect(errs.some((e) => e.includes('bad answer'))).toBe(true);
    expect(errs.some((e) => e.includes('duplicate'))).toBe(true);
    expect(errs.some((e) => e.includes('no answer'))).toBe(true);
    expect(errs.some((e) => e.includes('reviewId'))).toBe(true);
  });
});

describe('exercise content', () => {
  const ids = new Set(EXERCISES.map((e) => e.id));
  it('has unique IDs and resolvable variants', () => {
    expect(ids.size).toBe(EXERCISES.length);
    for (const e of EXERCISES) {
      if (e.easier) expect(ids.has(e.easier), `${e.id} easier`).toBe(true);
      if (e.harder) expect(ids.has(e.harder), `${e.id} harder`).toBe(true);
      expect(e.steps.length && e.setup.length && e.safety.length && e.stopIf.length && e.formErrors.length).toBeTruthy();
      expect(e.startRange.min).toBeLessThanOrEqual(e.startRange.max);
    }
  });
  it('every exercise has its own figure with a matching view', () => {
    for (const e of EXERCISES) {
      expect(POSES[e.id], e.id).toBeTruthy();
      expect(POSES[e.id].view, e.id).toBe(e.view);
    }
  });
  it('workout templates only reference library exercises', () => {
    for (const id of referencedExerciseIds()) expect(ids.has(id), id).toBe(true);
    expect(new Set(WORKOUTS.map((w) => w.id)).size).toBe(WORKOUTS.length);
  });
  it('contains no unsafe equipment or claims', () => {
    const text = JSON.stringify(EXERCISES).toLowerCase();
    for (const banned of ['pull-up bar', 'door anchor', 'towel pull', 'mewing', 'jaw trainer', 'to failure', 'grow taller', 'add inches']) {
      expect(text.includes(banned) && !text.includes(`no ${banned}`) && !text.includes(`not ${banned}`), banned).toBe(false);
    }
  });
});

describe('food & sources', () => {
  it('foods have unique ids and sane ranges; liver is flagged occasional', () => {
    expect(new Set(FOODS.map((f) => f.id)).size).toBe(FOODS.length);
    for (const f of FOODS) {
      expect(f.proteinG[0]).toBeLessThanOrEqual(f.proteinG[1]);
      expect(f.energyKcal[0]).toBeLessThanOrEqual(f.energyKcal[1]);
      expect(f.servingsPerBuyUnit).toBeGreaterThan(0);
    }
    const liver = FOODS.find((f) => f.id === 'chicken-liver')!;
    expect(liver.servingGrams).toBeLessThanOrEqual(75);
    expect(liver.note).toMatch(/once a week/);
    expect(PREP_CARDS.find((p) => p.id === 'prep-liver')!.steps.join(' ')).toMatch(/74 °C/);
  });
  it('sources are https links with claims', () => {
    for (const s of SOURCES) {
      expect(s.url.startsWith('https://')).toBe(true);
      expect(s.claim.length).toBeGreaterThan(20);
    }
  });
});
