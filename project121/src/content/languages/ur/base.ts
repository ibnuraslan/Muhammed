import type { Lesson } from '../../types';

/** Fields shared by every lesson in the Urdu track. */
export const UR_BASE: Pick<Lesson, 'track' | 'source' | 'license' | 'revision'> = {
  track: 'ur',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
};
