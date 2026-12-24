/**
 * Mandarin Chinese (zh) beginner conversational track — 24 lessons.
 * Original content written for PROJECT 121 (MIT, project licence).
 * Simplified characters; pinyin with tone marks; Mainland Mandarin usage.
 */
import type { Lesson } from '../../types';
import { ZH_LESSONS_A } from './lessons-a';
import { ZH_LESSONS_B } from './lessons-b';
import { ZH_LESSONS_C } from './lessons-c';

export const ZH_LESSONS: Lesson[] = [...ZH_LESSONS_A, ...ZH_LESSONS_B, ...ZH_LESSONS_C];
