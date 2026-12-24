/**
 * PROJECT 121 — Practical Arabic course (Saudi/Gulf colloquial + basic MSA reading).
 * 17 weeks × 5 lessons = 85 lessons, IDs 'ar-w01-l1' … 'ar-w17-l5', order 1–85.
 * Original content written for PROJECT 121 (MIT, project licence).
 *
 * Registers: 'gulf' = Saudi/Gulf colloquial, 'msa' = Modern Standard Arabic,
 * 'both' = used in both. Saudi speech varies by region (Najdi/Riyadh, Hijazi/Jeddah,
 * Eastern, Southern …); dialect notes name the variant where forms differ. No phrase is
 * claimed to be universal across all Arabic dialects.
 *
 * TRANSLITERATION SCHEME (beginner-friendly, consistent across all lessons)
 *   Long vowels ....... ā ī ū          (bāb, tīn, sūq)
 *   Gulf long vowels .. ē ō            for the Saudi pronunciation of MSA ay / aw
 *                                       (khēr ← khayr, yōm ← yawm, bēt ← bayt)
 *   Short vowels ...... a i u          (usually unwritten in Arabic script)
 *   ʾ  ء hamza ........ glottal stop, as in ‘uh-oh’ (masāʾ, suʾāl); omitted word-initially
 *   ʿ  ع ʿayn ......... voiced squeeze in the throat (ʿafwan, maʿa)
 *   ḥ  ح .............. breathy throat h (marḥaba, ḥammām)
 *   h  ه .............. ordinary English h (hina)
 *   kh خ .............. as in Scottish ‘loch’ (khubz)
 *   gh غ .............. gargled, like a French r (ghālī)
 *   q  ق .............. deep k (qahwa) — NOTE: Saudi colloquial very often says g
 *                       (gahwa, garīb, agdar). Lessons write g where Saudis say g and
 *                       give the MSA q-form in the dialect note.
 *   j  ج .............. as in ‘jam’ (some Gulf dialects say y)
 *   sh ش, th ث (think), dh ذ (this)
 *   ṣ ṣād, ḍ ḍād, ṭ ṭāʾ, ẓ ẓāʾ — ‘heavy’ (emphatic) s, d, t, dh;
 *                       in Najdi/Gulf speech ḍ and ẓ often sound the same
 *   Doubled letters ... written twice (ḥammām, sukkar)
 *   al- (the) ......... assimilated before ‘sun letters’ as pronounced
 *                       (as-salām, aṣ-ṣaydaliyya, an-nūr); feminine -a / -at before a noun
 *   Capitals .......... only for personal and place names (Khālid, Jidda, Maṣr)
 *
 * Typed practice answers list plain-ASCII variants (e.g. ‘shukran’, ‘afwan’) so learners
 * without special characters can answer; spoken output is never machine-evaluated.
 */
import type { Lesson } from '../../types';
import { AR_WEEK_01 } from './week01';
import { AR_WEEK_02 } from './week02';
import { AR_WEEK_03 } from './week03';
import { AR_WEEK_04 } from './week04';
import { AR_WEEK_05 } from './week05';
import { AR_WEEK_06 } from './week06';
import { AR_WEEK_07 } from './week07';
import { AR_WEEK_08 } from './week08';
import { AR_WEEK_09 } from './week09';
import { AR_WEEK_10 } from './week10';
import { AR_WEEK_11 } from './week11';
import { AR_WEEK_12 } from './week12';
import { AR_WEEK_13 } from './week13';
import { AR_WEEK_14 } from './week14';
import { AR_WEEK_15 } from './week15';
import { AR_WEEK_16 } from './week16';
import { AR_WEEK_17 } from './week17';

export const AR_LESSONS: Lesson[] = [
  ...AR_WEEK_01,
  ...AR_WEEK_02,
  ...AR_WEEK_03,
  ...AR_WEEK_04,
  ...AR_WEEK_05,
  ...AR_WEEK_06,
  ...AR_WEEK_07,
  ...AR_WEEK_08,
  ...AR_WEEK_09,
  ...AR_WEEK_10,
  ...AR_WEEK_11,
  ...AR_WEEK_12,
  ...AR_WEEK_13,
  ...AR_WEEK_14,
  ...AR_WEEK_15,
  ...AR_WEEK_16,
  ...AR_WEEK_17,
];
