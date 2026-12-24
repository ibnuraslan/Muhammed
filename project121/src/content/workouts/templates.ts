/**
 * Workout templates. Each strength slot holds a progression chain (easiest →
 * hardest). The variant actually used is the user's approved choice for that
 * chain, so difficulty follows completed sessions and user approval, never the
 * calendar alone.
 */

export interface WorkoutSlot {
  /** Stable key used for per-user progression state, e.g. 'push-horizontal'. */
  key: string;
  chain: string[];
  /** Sets by training level 1–5. */
  sets: [number, number, number, number, number];
  /** Optional override of the exercise's own start range (reps or seconds). */
  range?: { min: number; max: number };
  restSec?: number;
  note?: string;
  /** Included in the 15–20 minute abbreviated session. */
  key3?: boolean;
  /** Default chain index before the user approves any progression (0 = easiest). */
  startIndex?: number;
}

export interface ModuleItem {
  exerciseId: string;
  sets: number;
  /** Reps or seconds depending on exercise measure (per side when sided). */
  target: number;
}

export type WorkoutKind = 'strength' | 'posture' | 'face' | 'walk';

export interface WorkoutTemplate {
  id: string;
  name: string;
  kind: WorkoutKind;
  version: number;
  focus: string;
  warmup: ModuleItem[];
  main: WorkoutSlot[];
  cooldown: ModuleItem[];
}

const WARMUP: ModuleItem[] = [
  { exerciseId: 'march-in-place', sets: 1, target: 60 },
  { exerciseId: 'arm-circles', sets: 1, target: 30 },
  { exerciseId: 'hip-hinge-drill', sets: 1, target: 8 },
  { exerciseId: 'warmup-squat', sets: 1, target: 8 },
];

const WARMUP_UPPER: ModuleItem[] = [
  { exerciseId: 'march-in-place', sets: 1, target: 60 },
  { exerciseId: 'arm-circles', sets: 1, target: 30 },
  { exerciseId: 'shoulder-rolls', sets: 1, target: 30 },
  { exerciseId: 'warmup-squat', sets: 1, target: 8 },
];

const COOLDOWN: ModuleItem[] = [
  { exerciseId: 'chest-stretch-wall', sets: 1, target: 30 },
  { exerciseId: 'hip-flexor-stretch', sets: 1, target: 30 },
  { exerciseId: 'relaxed-breathing', sets: 1, target: 60 },
];

const COOLDOWN_LOWER: ModuleItem[] = [
  { exerciseId: 'hamstring-stretch-gentle', sets: 1, target: 30 },
  { exerciseId: 'quad-stretch-supported', sets: 1, target: 30 },
  { exerciseId: 'relaxed-breathing', sets: 1, target: 60 },
];

const PUSH = ['wall-pushup', 'incline-pushup', 'knee-pushup', 'pushup'];
const ROW = ['backpack-row-supported', 'backpack-row-bent'];
const SQUAT = ['bodyweight-squat', 'backpack-squat'];

export const WORKOUTS: WorkoutTemplate[] = [
  {
    id: 'fb-a',
    name: 'Full Body A',
    kind: 'strength',
    version: 1,
    focus: 'Squat, horizontal push, row, bridge, trunk',
    warmup: WARMUP,
    main: [
      { key: 'squat', chain: SQUAT, sets: [2, 2, 3, 3, 3], range: { min: 8, max: 12 }, key3: true },
      { key: 'push-horizontal', chain: PUSH, sets: [2, 2, 3, 3, 3], range: { min: 6, max: 12 }, key3: true, startIndex: 1 },
      { key: 'row', chain: ROW, sets: [2, 2, 3, 3, 3], range: { min: 8, max: 12 }, key3: true },
      { key: 'bridge', chain: ['glute-bridge', 'single-leg-glute-bridge'], sets: [2, 2, 2, 3, 3], range: { min: 10, max: 15 } },
      { key: 'trunk-a', chain: ['dead-bug'], sets: [2, 2, 2, 3, 3], range: { min: 6, max: 8 } },
    ],
    cooldown: COOLDOWN,
  },
  {
    id: 'fb-b',
    name: 'Full Body B',
    kind: 'strength',
    version: 1,
    focus: 'Lunge, push, row, hinge, side trunk',
    warmup: WARMUP,
    main: [
      { key: 'lunge', chain: ['reverse-lunge-supported', 'split-squat-supported'], sets: [2, 2, 3, 3, 3], range: { min: 6, max: 10 }, key3: true },
      { key: 'push-horizontal', chain: PUSH, sets: [2, 2, 3, 3, 3], range: { min: 6, max: 12 }, key3: true, startIndex: 1 },
      { key: 'row', chain: ROW, sets: [2, 2, 3, 3, 3], range: { min: 8, max: 12 }, key3: true },
      { key: 'hinge', chain: ['hip-hinge-drill', 'backpack-rdl'], sets: [2, 2, 3, 3, 3], range: { min: 8, max: 12 } },
      { key: 'side-trunk', chain: ['side-plank-knee', 'side-plank'], sets: [2, 2, 2, 3, 3], range: { min: 15, max: 25 } },
    ],
    cooldown: COOLDOWN_LOWER,
  },
  {
    id: 'upper-a',
    name: 'Upper A',
    kind: 'strength',
    version: 1,
    focus: 'Push-up, row, lateral raise, curl, triceps',
    warmup: WARMUP_UPPER,
    main: [
      { key: 'push-horizontal', chain: PUSH, sets: [2, 3, 3, 3, 3], range: { min: 6, max: 12 }, key3: true, startIndex: 1 },
      { key: 'row', chain: ROW, sets: [2, 3, 3, 3, 3], range: { min: 8, max: 12 }, key3: true },
      { key: 'lateral', chain: ['bottle-lateral-raise'], sets: [2, 2, 3, 3, 3], range: { min: 10, max: 15 }, restSec: 45, key3: true },
      { key: 'curl', chain: ['bottle-curl'], sets: [2, 2, 2, 3, 3], range: { min: 10, max: 15 }, restSec: 45 },
      { key: 'triceps', chain: ['close-grip-incline-pushup', 'bottle-overhead-triceps'], sets: [2, 2, 2, 2, 3], range: { min: 8, max: 12 }, restSec: 60 },
    ],
    cooldown: COOLDOWN,
  },
  {
    id: 'upper-b',
    name: 'Upper B',
    kind: 'strength',
    version: 1,
    focus: 'Push variation, row, rear shoulders, curl',
    warmup: WARMUP_UPPER,
    main: [
      { key: 'push-vertical', chain: ['incline-pushup', 'knee-pushup', 'pushup', 'pike-pushup'], sets: [2, 3, 3, 3, 3], range: { min: 6, max: 10 }, key3: true },
      { key: 'row-b', chain: ['backpack-row-bent', 'backpack-row-supported'], sets: [2, 3, 3, 3, 3], range: { min: 8, max: 12 }, key3: true },
      { key: 'rear-shoulder', chain: ['prone-ytw', 'bottle-reverse-fly'], sets: [2, 2, 3, 3, 3], range: { min: 8, max: 12 }, restSec: 45, key3: true },
      { key: 'curl', chain: ['bottle-curl'], sets: [2, 2, 2, 3, 3], range: { min: 10, max: 15 }, restSec: 45 },
      { key: 'press', chain: ['bottle-shoulder-press'], sets: [1, 2, 2, 2, 3], range: { min: 8, max: 12 }, restSec: 60, note: 'Optional — light, controlled, seated.' },
    ],
    cooldown: COOLDOWN,
  },
  {
    id: 'lower-a',
    name: 'Lower A',
    kind: 'strength',
    version: 1,
    focus: 'Squat, split squat, bridge, calf, trunk',
    warmup: WARMUP,
    main: [
      { key: 'squat', chain: SQUAT, sets: [2, 3, 3, 3, 3], range: { min: 8, max: 12 }, key3: true },
      { key: 'split-squat', chain: ['split-squat-supported'], sets: [2, 2, 3, 3, 3], range: { min: 6, max: 10 }, key3: true },
      { key: 'bridge', chain: ['glute-bridge', 'single-leg-glute-bridge'], sets: [2, 2, 3, 3, 3], range: { min: 10, max: 15 }, key3: true },
      { key: 'calf', chain: ['calf-raise', 'single-leg-calf-raise'], sets: [2, 2, 2, 3, 3], range: { min: 10, max: 15 }, restSec: 45 },
      { key: 'trunk-a', chain: ['dead-bug', 'forearm-plank'], sets: [2, 2, 2, 3, 3] },
    ],
    cooldown: COOLDOWN_LOWER,
  },
  {
    id: 'lower-b',
    name: 'Lower B',
    kind: 'strength',
    version: 1,
    focus: 'Reverse lunge, hinge, squat, calf, trunk',
    warmup: WARMUP,
    main: [
      { key: 'lunge', chain: ['reverse-lunge-supported', 'split-squat-supported'], sets: [2, 2, 3, 3, 3], range: { min: 6, max: 10 }, key3: true },
      { key: 'hinge', chain: ['hip-hinge-drill', 'backpack-rdl'], sets: [2, 3, 3, 3, 3], range: { min: 8, max: 12 }, key3: true },
      { key: 'squat', chain: SQUAT, sets: [1, 2, 2, 2, 3], range: { min: 8, max: 12 }, note: 'Only if knees and hips feel recovered.' },
      { key: 'calf', chain: ['calf-raise', 'single-leg-calf-raise'], sets: [2, 2, 2, 3, 3], range: { min: 10, max: 15 }, restSec: 45, key3: true },
      { key: 'trunk-b', chain: ['bird-dog', 'side-plank-knee', 'side-plank'], sets: [2, 2, 2, 3, 3] },
    ],
    cooldown: COOLDOWN_LOWER,
  },
  {
    id: 'posture',
    name: 'Posture & Mobility',
    kind: 'posture',
    version: 1,
    focus: 'Gentle, comfortable mobility — supports posture; does not lengthen bones',
    warmup: [],
    main: [],
    cooldown: [
      { exerciseId: 'chin-nods', sets: 1, target: 8 },
      { exerciseId: 'wall-slides', sets: 1, target: 8 },
      { exerciseId: 'cat-cow', sets: 1, target: 8 },
      { exerciseId: 'thoracic-rotation', sets: 1, target: 6 },
      { exerciseId: 'chest-stretch-wall', sets: 1, target: 30 },
      { exerciseId: 'hip-flexor-stretch', sets: 1, target: 30 },
      { exerciseId: 'wall-posture-check', sets: 1, target: 60 },
    ],
  },
  {
    id: 'walk',
    name: 'Easy walk & mobility',
    kind: 'walk',
    version: 1,
    focus: 'Low-impact movement for recovery',
    warmup: [],
    main: [],
    cooldown: [
      { exerciseId: 'easy-walk', sets: 1, target: 900 },
      { exerciseId: 'cat-cow', sets: 1, target: 8 },
      { exerciseId: 'hip-flexor-stretch', sets: 1, target: 30 },
      { exerciseId: 'childs-pose', sets: 1, target: 45 },
    ],
  },
  {
    id: 'face',
    name: 'Face & Grooming',
    kind: 'face',
    version: 1,
    focus: 'Relaxation, neutral jaw rest, breathing, articulation warm-up. No resistance, no pressure.',
    warmup: [],
    main: [],
    cooldown: [
      { exerciseId: 'relaxed-breathing', sets: 1, target: 60 },
      { exerciseId: 'shoulder-neck-release', sets: 1, target: 45 },
      { exerciseId: 'jaw-rest', sets: 1, target: 45 },
      { exerciseId: 'articulation-warmup', sets: 1, target: 60 },
    ],
  },
];

export function workoutById(id: string): WorkoutTemplate | undefined {
  return WORKOUTS.find((w) => w.id === id);
}

/** Exercise IDs referenced by templates (validated against the library in tests). */
export function referencedExerciseIds(): string[] {
  const ids = new Set<string>();
  for (const w of WORKOUTS) {
    for (const m of [...w.warmup, ...w.cooldown]) ids.add(m.exerciseId);
    for (const s of w.main) s.chain.forEach((c) => ids.add(c));
  }
  return [...ids];
}
