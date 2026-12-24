import { DEFAULT_SCHEDULE } from '../content/schedules';
import { DEFAULT_PROGRAMME } from '../domain/programme';
import type { Channel, GroomingItem, MealPlan, Singletons } from './schema';

export const DEFAULT_GROOMING: GroomingItem[] = [
  { id: 'g-teeth', title: 'Brush teeth twice, clean between teeth', cadence: 'daily', lastDone: null, enabled: true },
  { id: 'g-face', title: 'Gentle face wash; moisturiser if skin feels dry', cadence: 'daily', lastDone: null, enabled: true },
  { id: 'g-sun', title: 'Sunscreen before longer daylight exposure', cadence: 'daily', lastDone: null, enabled: true },
  { id: 'g-beard', title: 'Beard line check: neckline & cheek line (trim only if needed)', cadence: 'weekly', lastDone: null, enabled: true },
  { id: 'g-moustache', title: 'Trim moustache edge above the lip', cadence: 'weekly', lastDone: null, enabled: true },
  { id: 'g-hair', title: 'Buzz-cut refresh at barber or with clippers (when it grows out)', cadence: 'as-needed', lastDone: null, enabled: true },
  { id: 'g-nails', title: 'Nails', cadence: 'weekly', lastDone: null, enabled: true },
  { id: 'g-tools', title: 'Clean trimmer / razor', cadence: 'weekly', lastDone: null, enabled: true },
];

const day = () => ({
  morning: [{ foodId: 'milk', servings: 1 }, { foodId: 'banana', servings: 1 }],
  lunch: [{ foodId: 'rice-cooked', servings: 1 }, { foodId: 'chicken-breast', servings: 1 }, { foodId: 'mixed-veg', servings: 1 }],
  snack: [{ foodId: 'egg', servings: 2 }, { foodId: 'orange', servings: 1 }, { foodId: 'peanuts', servings: 1 }],
  dinner: [{ foodId: 'rice-cooked', servings: 1 }, { foodId: 'dhal', servings: 1 }, { foodId: 'milk', servings: 1 }],
});

export const DEFAULT_MEAL_PLAN: MealPlan = {
  days: {
    0: day(),
    1: { ...day(), dinner: [{ foodId: 'rice-cooked', servings: 1 }, { foodId: 'foul', servings: 1 }, { foodId: 'mixed-veg', servings: 1 }] },
    2: day(),
    3: { ...day(), lunch: [{ foodId: 'rice-cooked', servings: 1 }, { foodId: 'sardines', servings: 1 }, { foodId: 'mixed-veg', servings: 1 }] },
    4: day(),
    5: { ...day(), snack: [{ foodId: 'egg', servings: 2 }, { foodId: 'dates', servings: 1 }, { foodId: 'orange', servings: 1 }] },
    6: { ...day(), dinner: [{ foodId: 'rice-cooked', servings: 1 }, { foodId: 'chickpeas', servings: 1 }, { foodId: 'mixed-veg', servings: 1 }] },
  },
  liverWeekday: null,
  hydrationNote: 'Drink water regularly through the day and a little more around training and in hot weather.',
};

export function defaultChannels(nowIso: string): Channel[] {
  return [1, 2, 3, 4].map((n) => ({
    id: `channel-${n}`,
    name: `Channel ${n}`,
    type: n <= 2 ? 'scheduled' : 'active',
    weeklyBudgetMin: n <= 2 ? 30 : 150,
    frequency: n <= 2 ? 'Pre-scheduled' : '2–3 videos / week',
    nextAction: n <= 2 ? 'Check that the scheduled queue is still publishing' : 'Pick the next idea and draft a script',
    queuedUntil: null,
    checkEveryDays: n <= 2 ? 7 : 1,
    lastCheck: null,
    notes: '',
    order: n,
    archived: false,
    updatedAt: nowIso,
  }));
}

export function defaultSingletons(): Singletons {
  return {
    settings: {
      appName: 'PROJECT 121',
      theme: 'system',
      reducedMotion: 'system',
      showStreaks: false,
      hideAppearance: false,
      hideReferenceBoard: false,
      showHeightJournal: false,
      photoComparison: true,
      showTranslit: true,
      ignoreDiacritics: false,
      units: 'metric',
      backupReminderDays: 7,
      lastBackupAt: null,
      onboardingDone: false,
      mediaConsent: false,
      audioConsent: false,
      proteinEstimates: false,
      energyEstimates: false,
      langPriority: ['en', 'ar', 'ur', 'ru', 'zh'],
      langPaused: [],
      langStartWeek: { en: 1, ar: 1, ur: 5, ru: 9, zh: 9 },
      fillerPhrases: ['you know', 'like', 'basically', 'i mean', 'things like that'],
      trackFillers: false,
      demoMode: false,
      hydrationGlasses: 8,
      bookmarkedLessons: [],
      favoritePhrases: [],
    },
    profile: {
      displayName: '',
      adultConfirmed: false,
      age: null,
      heightCm: null,
      aspirationNote: '',
      weightKg: null,
      experience: 'new',
      equipment: ['floor space', 'wall', 'water bottles', 'backpack'],
      injuries: '',
      restriction: { has: false, cleared: false, note: '' },
      healthCheck: { active: false, note: '', assessed: false },
      healthNotes: '',
      goals: [
        { id: 'strength', enabled: true },
        { id: 'physique', enabled: true },
        { id: 'english', enabled: true },
        { id: 'arabic', enabled: true },
        { id: 'posture', enabled: true },
        { id: 'grooming', enabled: true },
        { id: 'confidence', enabled: true },
        { id: 'work', enabled: true },
        { id: 'urdu', enabled: true },
        { id: 'russian', enabled: true },
        { id: 'mandarin', enabled: true },
      ],
      food: { avoid: '', allergies: '', budgetWeeklySAR: null, fridge: true, freezer: true },
      languageLevels: { en: 'conversational', ar: 'zero', ur: 'zero', ru: 'zero', zh: 'zero' },
      officeDays: [0, 1, 2, 3, 4, 6],
      commuteMin: 10,
    },
    programme: DEFAULT_PROGRAMME,
    schedule: DEFAULT_SCHEDULE,
    progression: { state: {}, history: [] },
    grooming: DEFAULT_GROOMING,
    mealPlan: DEFAULT_MEAL_PLAN,
    prices: {},
    activeSessionId: null,
  };
}
