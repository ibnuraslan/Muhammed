/**
 * Heuristic filler-phrase counter for a transcript the learner TYPED themselves.
 * It is not speech recognition, not a diagnosis and not a measure of speech
 * quality. Matching is case-insensitive, on whole-word boundaries, and skips
 * common non-filler uses (e.g. "I like tea", "looks like rain").
 */

export const DEFAULT_FILLERS = ['you know', 'like', 'basically', 'i mean', 'things like that', 'kind of', 'sort of', 'actually', 'um', 'uh'];

export interface FillerCount {
  phrase: string;
  count: number;
}

function escapeRe(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

/** Words that commonly precede "like" when it is a verb or preposition, not a filler. */
const LIKE_NON_FILLER_BEFORE = new Set([
  'i', 'you', 'we', 'they', "don't", 'dont', 'would', "i'd", "we'd", "you'd", 'looks', 'look', 'looked', 'feel', 'feels', 'felt',
  'sounds', 'sound', 'seems', 'just', 'really', 'not', 'did', 'do', 'does', 'something', 'anything', 'nothing', 'more', 'much', 'most', 'people', 'he', 'she', 'it',
]);

export function normaliseTranscript(text: string): string {
  return text
    .toLowerCase()
    .replace(/[’‘]/g, "'")
    .replace(/\s+/g, ' ')
    .trim();
}

export function countWords(text: string): number {
  const t = normaliseTranscript(text);
  if (!t) return 0;
  return t.split(/\s+/).filter((w) => /[\p{L}\p{N}]/u.test(w)).length;
}

export function countFillers(text: string, phrases: string[] = DEFAULT_FILLERS): FillerCount[] {
  const t = normaliseTranscript(text);
  // Longest phrases first so "things like that" is not also counted as "like".
  const sorted = [...new Set(phrases.map((p) => p.toLowerCase().trim()).filter(Boolean))].sort((a, b) => b.length - a.length);
  let masked = t;
  const result: FillerCount[] = [];
  for (const phrase of sorted) {
    // Letters, digits, apostrophes and hyphens are word-internal ("know-how" ≠ "know").
    const re = new RegExp(`(^|[^\\p{L}\\p{N}'\\-])(${escapeRe(phrase)})(?=$|[^\\p{L}\\p{N}'\\-])`, 'gu');
    let count = 0;
    masked = masked.replace(re, (m: string, pre: string, _p: string, offset: number) => {
      if (phrase === 'like') {
        const before = masked.slice(0, offset + pre.length).trim().split(/\s+/).pop() ?? '';
        if (LIKE_NON_FILLER_BEFORE.has(before.replace(/[^a-z']/g, ''))) return m;
      }
      count++;
      return pre + '\u0000'.repeat(phrase.length);
    });
    result.push({ phrase, count });
  }
  return result.sort((a, b) => b.count - a.count || a.phrase.localeCompare(b.phrase));
}

/** Most repeated content words (3+ letters, excluding a small stopword list). */
const STOP = new Set('the and that this with for are was were have has had but not you your they them their there then than what when where which who will would could should can just very really about into from our out all one two also its it’s is be been being of to in on at as by or an a i we he she so if do did does my me us'.split(' '));

export function repeatedWords(text: string, top = 5): FillerCount[] {
  const counts = new Map<string, number>();
  for (const w of normaliseTranscript(text).split(/[^\p{L}\p{N}']+/u)) {
    if (w.length < 3 || STOP.has(w)) continue;
    counts.set(w, (counts.get(w) ?? 0) + 1);
  }
  return [...counts.entries()]
    .filter(([, c]) => c > 1)
    .map(([phrase, count]) => ({ phrase, count }))
    .sort((a, b) => b.count - a.count || a.phrase.localeCompare(b.phrase))
    .slice(0, top);
}
