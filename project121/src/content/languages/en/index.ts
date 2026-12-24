import type { Lesson } from '../../types';
import { EN_WEEK_01 } from './week01';
import { EN_WEEK_02 } from './week02';
import { EN_WEEK_03 } from './week03';
import { EN_WEEK_04 } from './week04';
import { EN_WEEK_05 } from './week05';
import { EN_WEEK_06 } from './week06';
import { EN_WEEK_07 } from './week07';
import { EN_WEEK_08 } from './week08';
import { EN_WEEK_09 } from './week09';
import { EN_WEEK_10 } from './week10';
import { EN_WEEK_11 } from './week11';
import { EN_WEEK_12 } from './week12';
import { EN_WEEK_13 } from './week13';
import { EN_WEEK_14 } from './week14';
import { EN_WEEK_15 } from './week15';
import { EN_WEEK_16 } from './week16';
import { EN_WEEK_17 } from './week17';

/** English communication course: 17 weeks × 5 lessons = 85 lessons, in programme order. */
export const EN_LESSONS: Lesson[] = [
  ...EN_WEEK_01,
  ...EN_WEEK_02,
  ...EN_WEEK_03,
  ...EN_WEEK_04,
  ...EN_WEEK_05,
  ...EN_WEEK_06,
  ...EN_WEEK_07,
  ...EN_WEEK_08,
  ...EN_WEEK_09,
  ...EN_WEEK_10,
  ...EN_WEEK_11,
  ...EN_WEEK_12,
  ...EN_WEEK_13,
  ...EN_WEEK_14,
  ...EN_WEEK_15,
  ...EN_WEEK_16,
  ...EN_WEEK_17,
];
