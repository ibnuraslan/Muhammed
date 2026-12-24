import type { Lesson, TrackId } from '../types';
import { EN_LESSONS } from './en';
import { AR_LESSONS } from './ar';
import { UR_LESSONS } from './ur/lessons';
import { RU_LESSONS } from './ru/lessons';
import { ZH_LESSONS } from './zh/lessons';

export const LESSONS_BY_TRACK: Record<TrackId, Lesson[]> = {
  en: [...EN_LESSONS].sort((a, b) => a.order - b.order),
  ar: [...AR_LESSONS].sort((a, b) => a.order - b.order),
  ur: [...UR_LESSONS].sort((a, b) => a.order - b.order),
  ru: [...RU_LESSONS].sort((a, b) => a.order - b.order),
  zh: [...ZH_LESSONS].sort((a, b) => a.order - b.order),
};

export const ALL_LESSONS: Lesson[] = Object.values(LESSONS_BY_TRACK).flat();
