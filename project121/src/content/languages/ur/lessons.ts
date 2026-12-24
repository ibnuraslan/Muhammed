/*
 * PROJECT 121 — beginner conversational Urdu track (24 lessons).
 * Original content written for PROJECT 121. MIT (project licence).
 *
 * Urdu text is written in the Perso-Arabic script (Nastaliq in print; many
 * devices render a Naskh-like style — same letters). No fluency claims: the
 * track builds a polite beginner foundation.
 *
 * ROMANISATION SCHEME (used consistently in every `translit` field)
 * ------------------------------------------------------------------
 *  Vowels
 *    a  short, as in "about"           ā  long, as in "father"
 *    i  short, as in "sit"             ī  long, as in "machine"
 *    u  short, as in "put"             ū  long, as in "rule"
 *    e  long, as in "café" (always long)
 *    o  long, as in "go" (always long)
 *    ai open e, as in "bed"/"hair":  hai, maiñ, baiṭhiye
 *    au as in "Paul":                 aur, nau, kaun
 *  Nasalisation
 *    ñ  after a vowel = that vowel is nasalised (nūn ghunna ں, or nasal ن
 *       before a consonant): hāñ, maiñ, nahīñ, kahāñ, pāñch, mileñge.
 *  Consonants
 *    h after a consonant = aspiration (a puff of air; letter ھ):
 *       kh, gh, ch → chh, jh, ṭh, ḍh, th, dh, ph, bh, ṛh
 *       (so "kh" in khānā is an aspirated k, NOT the sound of خ;
 *        "ph" is an aspirated p, NOT "f"; "th" is an aspirated dental t,
 *        NOT English "th").
 *    ṭ ḍ ṛ   retroflex (tongue tip curled back): ٹ ڈ ڑ
 *    t d     dental (tongue against the upper teeth): ت د
 *    ḳh = خ (rasp as in Scottish "loch")   ġh = غ (soft gargled g)
 *    q  = ق (k made further back; many speakers say k)
 *    sh = ش   ch = چ   j = ج   z = ز ذ ض ظ   s = س ص ث   h = ہ ح
 *    w  = و as a consonant   y = ی as a consonant
 *    ع is not marked; hamza between vowels is not marked (āiye, gaī).
 *    Doubled letters are held: acchā, bachche, chhuṭṭī, unnīs.
 *  Word endings
 *    final ا (alif) → -ā :  acchā, merā, beṭā
 *    final ہ pronounced as a vowel → -a :  shukriya, hafta, dobāra, gyāra
 *  Conventional spellings kept for very common words
 *    yeh (یہ "this", often said "ye"), woh (وہ "that / he / she", often
 *    said "wo"), acchā (اچھا), assalām-o-alaikum, alhamdulillāh,
 *    māshāallāh, inshāallāh.
 *
 *  Typed practice answers list both the diacritic form and common plain
 *  ASCII spellings so learners without special keyboards are accepted.
 */
import type { Lesson } from '../../types';
import { UR_LESSONS_01_08 } from './lessons-01-08';
import { UR_LESSONS_09_16 } from './lessons-09-16';
import { UR_LESSONS_17_24 } from './lessons-17-24';

export const UR_LESSONS: Lesson[] = [...UR_LESSONS_01_08, ...UR_LESSONS_09_16, ...UR_LESSONS_17_24];
