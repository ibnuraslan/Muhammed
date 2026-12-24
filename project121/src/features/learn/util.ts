/**
 * Answer comparison for typed recall. Only compares genuinely comparable text:
 * case, surrounding whitespace, repeated spaces and final punctuation are
 * ignored; diacritics/tone marks/Arabic short-vowel marks are ignored only
 * when the learner turns that on.
 */
export function normaliseAnswer(s: string, ignoreDiacritics: boolean): string {
  let t = s.normalize('NFC').toLowerCase().trim().replace(/[’‘`]/g, "'").replace(/\s+/g, ' ');
  t = t.replace(/[.!?。！？،؟,;:…]+$/u, '').trim();
  if (ignoreDiacritics) {
    t = t
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[\u064B-\u0652\u0670]/g, '') // Arabic harakat
      .normalize('NFC');
  }
  return t;
}

export function isCorrect(input: string, answers: string[], ignoreDiacritics: boolean): boolean {
  const n = normaliseAnswer(input, ignoreDiacritics);
  if (!n) return false;
  return answers.some((a) => normaliseAnswer(a, ignoreDiacritics) === n);
}

/** Feature-detected speech synthesis for the device's installed voices. */
export function canSpeak(lang: string): boolean {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) return false;
  const voices = window.speechSynthesis.getVoices();
  if (!voices.length) return true; // voices load async; try anyway
  const base = lang.split('-')[0];
  return voices.some((v) => v.lang.toLowerCase().startsWith(base));
}

export function speak(text: string, lang: string): void {
  try {
    const u = new SpeechSynthesisUtterance(text);
    u.lang = lang;
    u.rate = 0.85;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  } catch {
    /* unsupported */
  }
}

export function shuffle<T>(arr: T[], seed: number): T[] {
  const a = [...arr];
  let x = seed || 1;
  for (let i = a.length - 1; i > 0; i--) {
    x = (x * 1103515245 + 12345) % 2147483648;
    const j = x % (i + 1);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
