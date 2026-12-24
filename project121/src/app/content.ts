import type { ExerciseDef, Lesson, TrackId } from '../content/types';
import { EXERCISES } from '../content/exercises/exercises';
import type { ExerciseLookup } from '../domain/training';

/* Exercises are bundled with the app shell (Train needs them offline immediately). */
const EX_MAP = new Map<string, ExerciseDef>(EXERCISES.map((e) => [e.id, e]));
export const exerciseById = (id: string): ExerciseDef | undefined => EX_MAP.get(id);
export const lookupExercise: ExerciseLookup = (id) => EX_MAP.get(id);
export { EXERCISES };

/* Language lessons live in a separate chunk, loaded once at start-up and precached for offline use. */
let LESSONS: Record<TrackId, Lesson[]> = { en: [], ar: [], ur: [], ru: [], zh: [] };
let LESSON_MAP = new Map<string, Lesson>();

export async function loadLessons(): Promise<void> {
  const m = await import('../content/languages');
  LESSONS = m.LESSONS_BY_TRACK;
  LESSON_MAP = new Map(m.ALL_LESSONS.map((l) => [l.id, l]));
}

export function lessonsByTrack(): Record<TrackId, Lesson[]> {
  return LESSONS;
}

export function lessonById(id: string): Lesson | undefined {
  return LESSON_MAP.get(id);
}

/** Every vocab card across all lessons, keyed by vocab id. */
export function vocabIndex(): Map<string, { lesson: Lesson; item: Lesson['vocab'][number] }> {
  const m = new Map<string, { lesson: Lesson; item: Lesson['vocab'][number] }>();
  for (const l of LESSON_MAP.values()) for (const v of l.vocab) m.set(v.id, { lesson: l, item: v });
  return m;
}
