/**
 * Content contracts for PROJECT 121.
 *
 * All bundled content (exercises, figure poses, language lessons, foods, sources)
 * conforms to these types. IDs are stable: never rename an ID once shipped —
 * user records (logs, review states) reference them. If content changes
 * materially, bump `revision` instead.
 */

/* ------------------------------------------------------------------ */
/* Exercises                                                           */
/* ------------------------------------------------------------------ */

export type MovementPattern =
  | 'push'
  | 'pull'
  | 'squat'
  | 'hinge'
  | 'lunge'
  | 'trunk'
  | 'calf'
  | 'shoulder'
  | 'arms'
  | 'mobility'
  | 'warmup'
  | 'cardio'
  | 'relaxation'
  | 'balance';

export type ExerciseCategory =
  | 'warmup'
  | 'push'
  | 'pull'
  | 'shoulders-arms'
  | 'legs-hips'
  | 'core'
  | 'recovery'
  | 'posture'
  | 'face-grooming'
  | 'cooldown';

export interface SourceLink {
  title: string;
  url: string;
}

export interface ExerciseDef {
  /** Stable kebab-case ID, e.g. 'incline-pushup'. */
  id: string;
  name: string;
  category: ExerciseCategory;
  pattern: MovementPattern;
  /** Plain-language muscle names, e.g. ['chest', 'triceps', 'front shoulders']. */
  muscles: string[];
  /** e.g. ['none'], ['wall'], ['backpack'], ['2 water bottles'], ['sturdy chair or table edge']. */
  equipment: string[];
  /** 1 = very easy … 5 = advanced for a home trainee. */
  difficulty: 1 | 2 | 3 | 4 | 5;
  /** ID of an easier variant in the library, if any. */
  easier?: string;
  /** ID of a harder variant in the library, if any. */
  harder?: string;
  /** How a set is measured. */
  measure: 'reps' | 'time';
  /** True when each side is logged separately (e.g. split squat, side plank). */
  sided: boolean;
  /** Recommended starting range: reps (measure 'reps') or seconds (measure 'time'), per side when sided. */
  startRange: { min: number; max: number };
  /** Suggested rest between sets in seconds. */
  restSec: number;
  /** Approximate seconds per rep (for duration estimates); for timed moves use 1. */
  secPerRep: number;
  setup: string[];
  steps: string[];
  breathing: string;
  finish: string;
  formErrors: string[];
  safety: string[];
  /** Range-of-motion guidance. */
  rom: string;
  /** When to stop the exercise. */
  stopIf: string[];
  /** Accessibility / modification options. */
  adaptations: string[];
  /** Plain-language equipment substitutions or swap-outs (may name other IDs in prose). */
  substitutions: string[];
  /** Which view the demo figure uses. */
  view: 'side' | 'front';
  sources?: SourceLink[];
}

/* ---------------------- Figure animation ------------------------- */

/**
 * A 2D stick-figure pose. All coordinates are in a 200 x 200 viewBox,
 * y grows downward, the floor line is at y = 180.
 * "near" = limb closest to the viewer (drawn on top, darker);
 * "far" = limb furthest away (drawn behind, lighter).
 * For front views, near = figure's left side on screen, far = right side.
 */
export interface Point {
  x: number;
  y: number;
}

export interface Pose {
  head: Point; // centre of head circle
  neck: Point;
  hip: Point; // pelvis centre
  nearShoulder: Point;
  farShoulder: Point;
  nearElbow: Point;
  farElbow: Point;
  nearHand: Point;
  farHand: Point;
  nearHip: Point;
  farHip: Point;
  nearKnee: Point;
  farKnee: Point;
  nearFoot: Point;
  farFoot: Point;
  /** Optional heel/toe direction indicator; defaults to pointing right of foot. */
  nearToe?: Point;
  farToe?: Point;
}

export type PropKind = 'wall' | 'chair' | 'table' | 'backpack' | 'bottle' | 'mat' | 'step';

export interface FigureProp {
  kind: PropKind;
  /** For 'backpack'/'bottle': which hand(s) it follows, or a fixed point. */
  attach?: 'nearHand' | 'farHand' | 'bothHands' | 'back';
  /** Fixed rectangle for wall/chair/table/mat/step, in viewBox units. */
  rect?: { x: number; y: number; w: number; h: number };
}

export interface MotionArrow {
  from: Point;
  to: Point;
  /** Short label such as 'push', 'lower', 'hinge'. */
  label?: string;
}

export interface PoseAnimation {
  exerciseId: string;
  view: 'side' | 'front';
  /** Keyframes. The player interpolates 0 → 1 → … → last → back to 0 (yoyo) unless loop = 'cycle'. */
  keyframes: Pose[];
  /** Seconds per full repetition at 1x speed. */
  cycleSec: number;
  loop: 'yoyo' | 'cycle';
  /** Labels for the start and end still frames, e.g. ['Start: arms straight', 'End: chest near edge']. */
  stillLabels: [string, string];
  props?: FigureProp[];
  arrows?: MotionArrow[];
  /** Short accessible description of the whole movement. */
  description: string;
}

/* ------------------------------------------------------------------ */
/* Language lessons                                                    */
/* ------------------------------------------------------------------ */

export type TrackId = 'en' | 'ar' | 'ur' | 'ru' | 'zh';

export type Register =
  | 'neutral'
  | 'formal'
  | 'informal'
  | 'respectful'
  | 'msa' // Modern Standard Arabic
  | 'gulf' // Gulf / Saudi colloquial
  | 'both'; // understood in MSA and colloquial

export interface ExampleSentence {
  target: string;
  translit?: string;
  meaning: string;
}

export interface VocabItem {
  /** Stable, globally unique, e.g. 'ar-w01-l1-v03'. */
  id: string;
  /** Native script (Arabic, Urdu Nastaliq/Naskh, Cyrillic, simplified Chinese) or English phrase. */
  target: string;
  /** Beginner transliteration; for Mandarin: pinyin WITH tone marks; for Russian: Latin + stress mark. */
  translit?: string;
  /** English meaning. */
  meaning: string;
  register?: Register;
  /** e.g. 'Saudi/Gulf colloquial; MSA equivalent: …' */
  dialectNote?: string;
  example?: ExampleSentence;
  /** Pronunciation guidance in plain English. */
  pronunciation?: string;
}

export interface DialogueLine {
  speaker: string; // 'A' / 'B' or a role name
  target: string;
  translit?: string;
  meaning: string;
}

export type PracticeItem =
  | {
      kind: 'mcq';
      id: string;
      prompt: string;
      options: string[];
      answerIndex: number;
      explanation?: string;
    }
  | {
      kind: 'match';
      id: string;
      prompt: string;
      pairs: { left: string; right: string }[];
    }
  | {
      kind: 'typed';
      id: string;
      prompt: string;
      /** All vetted accepted answers. Comparison ignores case, surrounding spaces and final punctuation (and tone marks/diacritics if the learner turns that on). */
      answers: string[];
      hint?: string;
      explanation?: string;
    }
  | {
      kind: 'selfcheck';
      id: string;
      prompt: string;
      /** A model answer the learner compares themselves against. */
      modelAnswer: string;
    };

export interface RoleplayChoice {
  text: string;
  translit?: string;
  meaning: string;
  /** ID of the next node, or null to end. */
  next: string | null;
  /** Whether this is an appropriate response. */
  ok: boolean;
  feedback: string;
}

export interface RoleplayNode {
  id: string;
  /** What the other person says. */
  speaker: string;
  target: string;
  translit?: string;
  meaning: string;
  choices: RoleplayChoice[];
}

export interface EnglishExtras {
  /** 3–6 phrases: a weaker/vaguer version and a clearer natural alternative. */
  examples: { weak: string; better: string; note: string }[];
  /** A short passage (2–5 sentences) to read aloud with pauses marked by ' / '. */
  readAloud: string;
  /** Rewrite task: an unclear original and one sample clearer rewrite that keeps the meaning. */
  rewrite: { original: string; sample: string };
  /** Extra self-review items beyond the default checklist (optional). */
  selfReview?: string[];
}

export interface Lesson {
  /** Stable, globally unique, e.g. 'en-w01-l1', 'ar-w03-l2', 'zh-l07'. */
  id: string;
  track: TrackId;
  /** Programme week this lesson is designed for (1–17). Secondary tracks may use their own sequence weeks. */
  week: number;
  /** 1-based global order within the track. Must be unique and contiguous within a track. */
  order: number;
  level: 'starter' | 'beginner' | 'elementary' | 'intermediate' | 'upper-intermediate';
  topic: string;
  title: string;
  objective: string;
  /** Estimated minutes for the core lesson (5–25). */
  minutes: number;
  /** Lesson IDs that should be done first (may be empty). */
  prerequisites: string[];
  /** Short explanation (2–6 sentences). */
  explanation: string;
  /** For English: key phrases; for other tracks: vocabulary. 3–10 items. */
  vocab: VocabItem[];
  grammarNote?: string;
  dialogue?: DialogueLine[];
  /** At least 2 practice items, each with a checkable answer or a model answer. */
  practice: PracticeItem[];
  roleplay?: RoleplayNode[];
  speaking: { prompt: string; seconds: number };
  writing?: string;
  /** One useful, safe, optional real-life task. */
  realLife: string;
  /** Vocab IDs from EARLIER lessons in the same track to recycle in review. */
  reviewIds: string[];
  english?: EnglishExtras;
  /** e.g. 'Original content written for PROJECT 121'. */
  source: string;
  /** e.g. 'MIT (project licence)'. */
  license: string;
  revision: number;
}

/* ------------------------------------------------------------------ */
/* Food                                                                */
/* ------------------------------------------------------------------ */

export interface FoodItem {
  id: string;
  name: string;
  group: 'dairy' | 'eggs' | 'fruit' | 'vegetables' | 'grains' | 'legumes' | 'meat-poultry' | 'fish' | 'nuts-seeds' | 'other';
  /** Household serving description, e.g. '1 large egg', '1 glass (250 ml)'. */
  serving: string;
  servingGrams: number;
  /** Approximate values per serving; ranges reflect variation. */
  proteinG: [number, number];
  energyKcal: [number, number];
  state: 'raw' | 'cooked' | 'as sold';
  confidence: 'typical' | 'rough';
  note?: string;
  source: string;
  /** Default purchase unit for the grocery list. */
  buyUnit: 'pack' | 'kg' | 'L' | 'dozen' | 'piece' | 'can' | 'bunch';
  /** Servings contained in one buy unit (approximate). */
  servingsPerBuyUnit: number;
}

export interface EvidenceSource {
  id: string;
  title: string;
  publisher: string;
  url: string;
  /** Date published/reviewed if known, else 'n.d.'. */
  date: string;
  /** The concise claim this source supports in the app. */
  claim: string;
  topic: 'height' | 'face' | 'activity' | 'symptoms' | 'nutrition' | 'food-safety' | 'sleep' | 'deployment' | 'speech' | 'other';
}
