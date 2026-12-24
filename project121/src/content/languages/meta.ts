import type { TrackId } from '../types';

export interface TrackMeta {
  id: TrackId;
  name: string;
  native: string;
  dir: 'ltr' | 'rtl';
  lang: string; // BCP-47 for the target-language strings
  role: string;
}

export const TRACKS: TrackMeta[] = [
  { id: 'en', name: 'English', native: 'English', dir: 'ltr', lang: 'en', role: 'Clarity, vocabulary and confident speaking — every study day.' },
  { id: 'ar', name: 'Arabic', native: 'العربية', dir: 'rtl', lang: 'ar', role: 'Practical everyday Arabic (Gulf/Saudi focus, MSA noted) — core daily track.' },
  { id: 'ur', name: 'Urdu', native: 'اردو', dir: 'rtl', lang: 'ur', role: 'Conversational foundation — short rotation from week 5.' },
  { id: 'ru', name: 'Russian', native: 'Русский', dir: 'ltr', lang: 'ru', role: 'Cyrillic and basic conversation — small rotation from week 9.' },
  { id: 'zh', name: 'Mandarin', native: '中文', dir: 'ltr', lang: 'zh-Hans', role: 'Pinyin, tones and basic conversation — small rotation from week 9.' },
];

export function trackMeta(id: TrackId): TrackMeta {
  return TRACKS.find((t) => t.id === id)!;
}

/** Map goals to tracks so disabling a goal hides its language work. */
export const TRACK_GOAL: Record<TrackId, 'english' | 'arabic' | 'urdu' | 'russian' | 'mandarin'> = {
  en: 'english',
  ar: 'arabic',
  ur: 'urdu',
  ru: 'russian',
  zh: 'mandarin',
};
