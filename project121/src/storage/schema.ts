/**
 * Persistent entity types. Every record has a stable string `id`. Relationships
 * use IDs only. Daily records use local civil dates (YYYY-MM-DD).
 */

import type { TrackId } from '../content/types';
import type { ScheduleConfig } from '../content/schedules';
import type { CivilDate } from '../domain/date';
import type { GroceryEntry } from '../domain/grocery';
import type { ProgrammeConfig } from '../domain/programme';
import type { ReviewState } from '../domain/srs';
import type { TaskOccurrence, TaskTemplate } from '../domain/tasks';
import type { PlannedExercise, ReadinessChoice, SessionOption } from '../domain/training';

export const SCHEMA_VERSION = 1;

export type GoalId =
  | 'strength'
  | 'physique'
  | 'posture'
  | 'grooming'
  | 'english'
  | 'arabic'
  | 'urdu'
  | 'russian'
  | 'mandarin'
  | 'confidence'
  | 'work';

export const GOAL_LABELS: Record<GoalId, string> = {
  strength: 'Strength',
  physique: 'Muscular physique',
  posture: 'Posture & mobility',
  grooming: 'Grooming',
  english: 'English fluency & clarity',
  arabic: 'Practical Arabic',
  urdu: 'Urdu',
  russian: 'Russian',
  mandarin: 'Mandarin Chinese',
  confidence: 'Social confidence',
  work: 'Work & channel organisation',
};

export interface AppSettings {
  appName: string;
  theme: 'system' | 'light' | 'dark';
  reducedMotion: 'system' | 'on' | 'off';
  showStreaks: boolean;
  hideAppearance: boolean;
  hideReferenceBoard: boolean;
  showHeightJournal: boolean;
  photoComparison: boolean;
  showTranslit: boolean;
  ignoreDiacritics: boolean;
  units: 'metric' | 'imperial';
  backupReminderDays: number;
  lastBackupAt: string | null;
  onboardingDone: boolean;
  mediaConsent: boolean;
  audioConsent: boolean;
  proteinEstimates: boolean;
  energyEstimates: boolean;
  /** Ordered priority of language tracks. */
  langPriority: TrackId[];
  langPaused: TrackId[];
  /** Programme week from which each secondary track enters the rotation. */
  langStartWeek: Record<TrackId, number>;
  fillerPhrases: string[];
  trackFillers: boolean;
  demoMode: boolean;
  hydrationGlasses: number;
  bookmarkedLessons: string[];
  favoritePhrases: string[];
}

export interface UserProfile {
  displayName: string;
  adultConfirmed: boolean;
  age: number | null;
  heightCm: number | null;
  /** Optional, private aspiration note — never used for progress bars or predictions. */
  aspirationNote: string;
  weightKg: number | null;
  experience: 'new' | 'some' | 'regular';
  equipment: string[];
  injuries: string;
  restriction: { has: boolean; cleared: boolean; note: string };
  /** A private symptom reminder (e.g. "get X checked before strenuous training"). Stored locally only. */
  healthCheck: { active: boolean; note: string; assessed: boolean };
  healthNotes: string;
  goals: { id: GoalId; enabled: boolean }[];
  food: { avoid: string; allergies: string; budgetWeeklySAR: number | null; fridge: boolean; freezer: boolean };
  languageLevels: Record<TrackId, 'zero' | 'some' | 'conversational'>;
  officeDays: number[];
  commuteMin: number;
}

export interface ProgressionStore {
  state: Record<string, number>;
  history: { at: string; slotKey: string; from: number; to: number; reason: string }[];
}

export interface GroomingItem {
  id: string;
  title: string;
  cadence: 'daily' | 'weekly' | 'as-needed' | 'monthly';
  lastDone: CivilDate | null;
  enabled: boolean;
}

export type MealSlot = 'morning' | 'lunch' | 'snack' | 'dinner';

export interface MealPlan {
  /** weekday (0–6) → slot → list of {foodId, servings} */
  days: Record<number, Record<MealSlot, { foodId: string; servings: number }[]>>;
  liverWeekday: number | null;
  hydrationNote: string;
}

export interface Singletons {
  settings: AppSettings;
  profile: UserProfile;
  programme: ProgrammeConfig;
  schedule: ScheduleConfig;
  progression: ProgressionStore;
  grooming: GroomingItem[];
  mealPlan: MealPlan;
  prices: Record<string, { price: number; qty: number; unit: GroceryEntry['unit'] }>;
  activeSessionId: string | null;
}

/* ------------------------------ Collections ----------------------------- */

export interface SetLog {
  id: string;
  setIndex: number;
  side: 'left' | 'right' | null;
  /** Actual reps, or seconds for timed exercises. */
  value: number | null;
  load: string;
  rir: number | null;
  note: string;
  skipped: boolean;
  at: string;
}

export interface LoggedExercise {
  uid: string;
  plannedExerciseId: string;
  /** The variation actually performed (may differ when substituted). */
  exerciseId: string;
  substitutedFrom: string | null;
  slotKey?: string;
  phase: PlannedExercise['phase'];
  plannedSets: number;
  range: { min: number; max: number };
  restSec: number;
  sets: SetLog[];
  skipped: boolean;
  painFlag: boolean;
}

export interface WorkoutLog {
  id: string;
  date: CivilDate;
  templateId: string;
  templateVersion: number;
  option: SessionOption;
  level: number;
  title: string;
  status: 'in-progress' | 'done' | 'abandoned';
  startedAt: string;
  endedAt: string | null;
  pausedMs: number;
  pausedAt: string | null;
  exercises: LoggedExercise[];
  cursor: { exercise: number; set: number; side: 'left' | 'right' | null };
  /** Persisted absolute rest-end time (ISO) so timers survive reloads. */
  restEndsAt: string | null;
  readinessId: string | null;
  energyAfter: number | null;
  soreness: number | null;
  notes: string;
  updatedAt: string;
}

export interface ReadinessLog {
  id: string;
  date: CivilDate;
  at: string;
  energy: number;
  sleepHours: number | null;
  pain: 'none' | 'soreness' | 'sharp';
  ill: boolean;
  redFlags: string[];
  choice: ReadinessChoice;
  updatedAt: string;
}

export interface LessonAttempt {
  id: string;
  lessonId: string;
  track: TrackId;
  revision: number;
  date: CivilDate;
  startedAt: string;
  completedAt: string | null;
  minutes: number;
  correct: number;
  total: number;
  selfReview: string[];
  notes: string;
  transcript: string;
  confidence: number | null;
  updatedAt: string;
}

export interface MediaMeta {
  id: string;
  kind: 'reference' | 'progress' | 'recording';
  /** For references: 'face-current' | 'face-inspiration' | 'grooming' | 'physique'. */
  slot: string | null;
  mime: string;
  size: number;
  width: number | null;
  height: number | null;
  durationSec: number | null;
  date: CivilDate;
  label: string;
  lessonId: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface FoodLog {
  id: string; // `${date}:${slot}`
  date: CivilDate;
  slot: MealSlot;
  done: boolean;
  items: { foodId: string; servings: number }[];
  note: string;
  updatedAt: string;
}

export interface Measurement {
  id: string;
  date: CivilDate;
  kind: 'height' | 'weight' | 'waist' | 'chest' | 'arm' | 'other';
  value: number | null; // null = "not measured"
  unit: 'cm' | 'kg' | 'in' | 'lb';
  method: string;
  timeOfDay: string;
  note: string;
  updatedAt: string;
}

export interface SleepLog {
  id: string; // date of the wake-up morning
  date: CivilDate;
  bedtime: number | null; // minutes
  wake: number | null;
  hours: number | null;
  note: string;
  updatedAt: string;
}

export interface DailyReview {
  id: string; // date
  date: CivilDate;
  energy: number | null;
  learned: string;
  improve: string;
  top3: string[];
  notes: string;
  updatedAt: string;
}

export interface WeeklyReview {
  id: string; // `week-${n}` or 'final'
  week: number;
  createdAt: string;
  wentWell: string;
  adjust: string;
  energy: number | null;
  priorities: string;
  nextWeek: string;
  socialComfortable: string;
  socialImprove: string;
  socialSuccess: string;
  socialNextStep: string;
  acceptedAdjustments: string[];
  updatedAt: string;
}

export type ChannelStage = 'Idea' | 'Research' | 'Script' | 'Voice/Assets' | 'Edit/Render' | 'Schedule' | 'Published';
export const CHANNEL_STAGES: ChannelStage[] = ['Idea', 'Research', 'Script', 'Voice/Assets', 'Edit/Render', 'Schedule', 'Published'];

export interface Channel {
  id: string;
  name: string;
  type: 'scheduled' | 'active';
  weeklyBudgetMin: number;
  frequency: string;
  nextAction: string;
  queuedUntil: CivilDate | null;
  checkEveryDays: number;
  lastCheck: CivilDate | null;
  notes: string;
  order: number;
  archived: boolean;
  updatedAt: string;
}

export interface ContentItem {
  id: string;
  channelId: string;
  title: string;
  stage: ChannelStage;
  due: CivilDate | null;
  publishDate: CivilDate | null;
  estMin: number | null;
  spentMin: number;
  priority: 1 | 2 | 3;
  checklist: { id: string; title: string; done: boolean }[];
  notes: string;
  deletedAt: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface SocialLog {
  id: string; // date
  date: CivilDate;
  challengeId: string;
  done: boolean;
  comfort: number | null;
  note: string;
  updatedAt: string;
}

export interface ActivityEntry {
  id: string;
  at: string;
  date: CivilDate;
  text: string;
}

export interface Collections {
  tasks: TaskTemplate;
  occurrences: TaskOccurrence;
  sessions: WorkoutLog;
  readiness: ReadinessLog;
  reviews: ReviewState;
  attempts: LessonAttempt;
  media: MediaMeta;
  foodLogs: FoodLog;
  groceries: GroceryEntry;
  measurements: Measurement;
  sleep: SleepLog;
  dailyReviews: DailyReview;
  weeklyReviews: WeeklyReview;
  channels: Channel;
  content: ContentItem;
  social: SocialLog;
  activity: ActivityEntry;
}

export type CollectionName = keyof Collections;

export const COLLECTIONS: CollectionName[] = [
  'tasks', 'occurrences', 'sessions', 'readiness', 'reviews', 'attempts', 'media', 'foodLogs', 'groceries',
  'measurements', 'sleep', 'dailyReviews', 'weeklyReviews', 'channels', 'content', 'social', 'activity',
];

export const SINGLETON_KEYS: (keyof Singletons)[] = [
  'settings', 'profile', 'programme', 'schedule', 'progression', 'grooming', 'mealPlan', 'prices', 'activeSessionId',
];

/** Collections that contain personal health/body data (excluded from "safe" CSV by default). */
export const SENSITIVE_COLLECTIONS: CollectionName[] = ['measurements', 'readiness'];
