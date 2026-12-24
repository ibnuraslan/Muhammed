/**
 * Small helpers shared by the Mandarin (zh) lesson files.
 * Original content written for PROJECT 121.
 */

/** Fields every zh lesson shares. */
export const ZH_META = {
  track: 'zh',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/**
 * Builds a list of accepted pinyin answers: each form as given, plus the same
 * form with internal spaces removed (learners often type "nihao" or "ni3hao3").
 * Forms containing Chinese characters are kept exactly as written.
 */
export function pinyinAnswers(...forms: string[]): string[] {
  const out = new Set<string>();
  for (const f of forms) {
    out.add(f);
    if (!/[\u4e00-\u9fff]/.test(f)) {
      const joined = f.replace(/\s+/g, '');
      if (joined !== f) out.add(joined);
    }
  }
  return [...out];
}
