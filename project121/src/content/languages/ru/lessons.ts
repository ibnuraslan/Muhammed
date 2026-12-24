import type { Lesson } from '../../types';
import { RU_LESSONS_01_08 } from './lessons-01-08';
import { RU_LESSONS_09_16 } from './lessons-09-16';
import { RU_LESSONS_17_24 } from './lessons-17-24';

/**
 * Beginner conversational Russian track (24 lessons, programme weeks 9–17).
 * Original content written for PROJECT 121.
 */
export const RU_LESSONS: Lesson[] = [...RU_LESSONS_01_08, ...RU_LESSONS_09_16, ...RU_LESSONS_17_24];
