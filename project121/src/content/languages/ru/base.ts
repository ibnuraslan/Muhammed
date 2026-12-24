import type { Lesson } from '../../types';

/**
 * Fields shared by every lesson in the beginner Russian (ru) track.
 *
 * Transliteration convention used throughout the track: letter-by-letter Latin
 * spelling with an acute accent on the stressed vowel of every word of two or
 * more syllables (e.g. "spasíbo", "molokó"). Vowel reduction (unstressed о
 * sounding like "a", etc.) is explained in each item's pronunciation note rather
 * than baked into the spelling, so the Latin line always maps back to the
 * Cyrillic. Soft sign ь = apostrophe ('), hard sign ъ = ″.
 */
export const RU_BASE: Pick<Lesson, 'track' | 'source' | 'license' | 'revision'> = {
  track: 'ru',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
};
