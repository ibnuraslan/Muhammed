import type { ScheduleTemplate, TemplateBlock } from '../domain/schedule';

/**
 * Generic, editable schedule templates. Times are a starting example only —
 * the user edits all of them (including prayer/mosque times, which are never
 * computed automatically).
 */

const h = (s: string): number => {
  const [hh, mm] = s.split(':').map(Number);
  return hh * 60 + mm;
};

function b(
  id: string,
  title: string,
  start: string,
  end: string,
  category: TemplateBlock['category'],
  opts: Partial<TemplateBlock> = {},
): TemplateBlock {
  const fixed = opts.fixed ?? !opts.activity;
  return {
    id,
    title,
    start: h(start),
    end: h(end),
    category,
    fixed,
    protected: opts.protected ?? (['sleep', 'prayer', 'office'] as string[]).includes(category),
    ...opts,
  };
}

const SLEEP = b('sleep', 'Sleep opportunity', '21:15', '05:00', 'sleep', { fixed: true, protected: true });

export const WORKDAY: ScheduleTemplate = {
  id: 'workday',
  name: 'Office day',
  description: 'Office day with morning and evening mosque commitments.',
  blocks: [
    b('fajr', 'Wake, mosque/prayer, personal time', '05:00', '06:00', 'prayer'),
    b('breakfast', 'Breakfast, hydration, get ready', '06:00', '06:15', 'meal'),
    b('ar-core', 'Arabic core lesson', '06:15', '06:35', 'language', { activity: 'lang-ar', window: { earliest: h('06:00'), latest: h('06:40') }, minDuration: 10, priority: 2 }),
    b('en-micro', 'English speaking micro-session', '06:35', '06:50', 'language', { activity: 'lang-en', window: { earliest: h('06:00'), latest: h('06:45') }, minDuration: 5, priority: 2 }),
    b('commute-am', 'Buffer / commute', '06:50', '07:00', 'commute'),
    b('office', 'Office (protected)', '07:00', '16:00', 'office'),
    b('snack', 'Light snack, get changed', '16:00', '16:05', 'meal'),
    b('workout', 'Strength workout or recovery', '16:05', '16:45', 'training', { activity: 'workout', window: { earliest: h('16:05'), latest: h('16:20') }, minDuration: 15, priority: 1 }),
    b('shower', 'Shower, grooming, travel buffer', '16:45', '17:00', 'hygiene'),
    b('mosque-pm', 'Mosque/prayer and travel', '17:00', '20:00', 'prayer'),
    b('dinner', 'Dinner, hydration, transition', '20:00', '20:25', 'meal'),
    b('channel', 'Priority channel production', '20:25', '20:55', 'channel', { activity: 'channel', window: { earliest: h('20:25'), latest: h('20:45') }, minDuration: 15, priority: 3 }),
    b('check', 'Other channel check or language review', '20:55', '21:05', 'channel', { activity: 'channel-check', window: { earliest: h('20:25'), latest: h('21:00') }, priority: 4 }),
    b('plan', 'Plan tomorrow, hygiene, wind-down', '21:05', '21:15', 'planning', { activity: 'plan-tomorrow', window: { earliest: h('20:45'), latest: h('21:05') }, priority: 2 }),
    SLEEP,
  ],
};

export const FRIDAY: ScheduleTemplate = {
  id: 'friday',
  name: 'Friday',
  description: 'Day without office. Set your own Friday mosque times.',
  blocks: [
    b('fajr', 'Wake, mosque/prayer, personal time', '05:00', '06:00', 'prayer'),
    b('breakfast', 'Breakfast, hydration', '06:00', '06:30', 'meal'),
    b('ar-core', 'Arabic core lesson', '07:00', '07:25', 'language', { activity: 'lang-ar', window: { earliest: h('06:30'), latest: h('10:00') }, minDuration: 10, priority: 2 }),
    b('en-micro', 'English speaking practice', '07:30', '07:50', 'language', { activity: 'lang-en', window: { earliest: h('06:30'), latest: h('10:30') }, minDuration: 5, priority: 2 }),
    b('secondary', 'Secondary language (rotation)', '08:00', '08:15', 'language', { activity: 'lang-secondary', window: { earliest: h('07:00'), latest: h('16:00') }, priority: 4 }),
    b('workout', 'Training or recovery', '09:00', '09:40', 'training', { activity: 'workout', window: { earliest: h('08:00'), latest: h('16:00') }, minDuration: 15, priority: 1 }),
    b('jumuah', 'Friday mosque commitments (edit times)', '11:15', '13:15', 'prayer'),
    b('lunch', 'Lunch', '13:15', '14:00', 'meal'),
    b('channel', 'Channel batch session', '14:30', '15:30', 'channel', { activity: 'channel', window: { earliest: h('14:00'), latest: h('16:30') }, minDuration: 30, priority: 3 }),
    b('mosque-pm', 'Mosque/prayer and travel', '17:00', '20:00', 'prayer'),
    b('dinner', 'Dinner', '20:00', '20:30', 'meal'),
    b('plan', 'Weekly review / plan tomorrow', '20:30', '20:50', 'planning', { activity: 'review', window: { earliest: h('20:30'), latest: h('21:00') }, priority: 2 }),
    SLEEP,
  ],
};

export const DAY_OFF: ScheduleTemplate = {
  id: 'dayoff',
  name: 'Day off',
  description: 'No office. More room for batching channels and longer practice.',
  blocks: [
    b('fajr', 'Wake, mosque/prayer, personal time', '05:00', '06:00', 'prayer'),
    b('breakfast', 'Breakfast, hydration', '06:00', '06:30', 'meal'),
    b('ar-core', 'Arabic lesson + practice', '07:00', '07:25', 'language', { activity: 'lang-ar', window: { earliest: h('06:30'), latest: h('11:00') }, minDuration: 10, priority: 2 }),
    b('en-micro', 'English speaking practice', '07:30', '07:50', 'language', { activity: 'lang-en', window: { earliest: h('06:30'), latest: h('11:00') }, minDuration: 5, priority: 2 }),
    b('secondary', 'Secondary language (rotation)', '08:00', '08:15', 'language', { activity: 'lang-secondary', window: { earliest: h('07:00'), latest: h('16:00') }, priority: 4 }),
    b('workout', 'Training or recovery', '09:00', '09:40', 'training', { activity: 'workout', window: { earliest: h('08:00'), latest: h('16:00') }, minDuration: 15, priority: 1 }),
    b('channel', 'Channel batch session', '10:00', '11:30', 'channel', { activity: 'channel', window: { earliest: h('09:45'), latest: h('15:00') }, minDuration: 30, priority: 3 }),
    b('lunch', 'Lunch', '12:30', '13:15', 'meal'),
    b('mosque-pm', 'Mosque/prayer and travel', '17:00', '20:00', 'prayer'),
    b('dinner', 'Dinner', '20:00', '20:30', 'meal'),
    b('plan', 'Plan tomorrow, wind-down', '20:30', '20:45', 'planning', { activity: 'plan-tomorrow', window: { earliest: h('20:30'), latest: h('21:00') }, priority: 2 }),
    SLEEP,
  ],
};

export const LONG_WORKDAY: ScheduleTemplate = {
  id: 'longday',
  name: 'Long workday',
  description: 'Office runs late. Short workout or recovery; one short language action.',
  blocks: [
    b('fajr', 'Wake, mosque/prayer, personal time', '05:00', '06:00', 'prayer'),
    b('breakfast', 'Breakfast, hydration, get ready', '06:00', '06:15', 'meal'),
    b('ar-core', 'Arabic review (short)', '06:15', '06:30', 'language', { activity: 'lang-ar', window: { earliest: h('06:00'), latest: h('06:40') }, minDuration: 5, priority: 2 }),
    b('en-micro', 'English micro-practice', '06:30', '06:40', 'language', { activity: 'lang-en', window: { earliest: h('06:00'), latest: h('06:45') }, minDuration: 5, priority: 3 }),
    b('commute-am', 'Buffer / commute', '06:50', '07:00', 'commute'),
    b('office', 'Office (long day)', '07:00', '17:00', 'office'),
    b('mosque-pm', 'Mosque/prayer and travel', '17:00', '20:00', 'prayer'),
    b('dinner', 'Dinner, hydration', '20:00', '20:25', 'meal'),
    b('workout', 'Short session or mobility (15–20 min)', '20:25', '20:45', 'training', { activity: 'workout', window: { earliest: h('20:25'), latest: h('20:40') }, minDuration: 10, priority: 2 }),
    b('plan', 'Plan tomorrow, wind-down', '20:50', '21:05', 'planning', { activity: 'plan-tomorrow', window: { earliest: h('20:45'), latest: h('21:00') }, priority: 2 }),
    SLEEP,
  ],
};

export const TRAVEL: ScheduleTemplate = {
  id: 'travel',
  name: 'Travel day',
  description: 'Minimum viable day: sleep, meals, prayer, one short language action, optional walk.',
  blocks: [
    b('fajr', 'Wake, prayer, personal time', '05:00', '06:00', 'prayer'),
    b('breakfast', 'Breakfast', '06:00', '06:30', 'meal'),
    b('en-micro', 'One short language action (5–10 min)', '06:30', '06:40', 'language', { activity: 'lang-ar', window: { earliest: h('06:30'), latest: h('20:00') }, minDuration: 5, priority: 3 }),
    b('travel', 'Travel (edit times)', '08:00', '16:00', 'commute'),
    b('workout', 'Optional easy walk / mobility', '17:00', '17:15', 'recovery', { activity: 'mobility', window: { earliest: h('16:00'), latest: h('20:00') }, priority: 5 }),
    b('dinner', 'Dinner', '19:30', '20:00', 'meal'),
    b('plan', 'Plan tomorrow', '20:30', '20:40', 'planning', { activity: 'plan-tomorrow', window: { earliest: h('20:00'), latest: h('21:00') }, priority: 3 }),
    SLEEP,
  ],
};

export const RECOVERY_DAY: ScheduleTemplate = {
  id: 'recovery',
  name: 'Illness / recovery',
  description: 'Rest first. No strength training. Optional 5-minute review only if you feel up to it.',
  blocks: [
    b('fajr', 'Prayer / rest as able', '05:00', '06:00', 'prayer'),
    b('breakfast', 'Breakfast, fluids', '06:30', '07:00', 'meal'),
    b('rest-am', 'Rest', '07:00', '12:00', 'recovery'),
    b('lunch', 'Lunch, fluids', '12:00', '12:45', 'meal'),
    b('review', 'Optional 5-min language review', '15:00', '15:05', 'language', { activity: 'lang-ar', window: { earliest: h('13:00'), latest: h('19:00') }, priority: 5 }),
    b('dinner', 'Dinner, fluids', '19:00', '19:30', 'meal'),
    b('sleep-early', 'Early sleep opportunity', '20:30', '05:00', 'sleep', { fixed: true, protected: true }),
  ],
};

export const FASTING: ScheduleTemplate = {
  id: 'fasting',
  name: 'Fasting day (edit to your local times)',
  description: 'Prioritise rest, food and fluids in permitted windows. Only gentle mobility or a light session at a time you choose — never a strenuous workout while fasting.',
  blocks: [
    b('suhoor', 'Pre-dawn meal & fluids (edit time)', '03:45', '04:30', 'meal'),
    b('fajr', 'Prayer / rest', '04:30', '05:30', 'prayer'),
    b('sleep-am', 'Rest / sleep', '05:30', '06:30', 'sleep', { fixed: true, protected: true }),
    b('ar-core', 'Arabic lesson (short)', '06:30', '06:45', 'language', { activity: 'lang-ar', window: { earliest: h('06:30'), latest: h('07:00') }, minDuration: 5, priority: 2 }),
    b('office', 'Office (edit hours)', '07:00', '15:00', 'office'),
    b('rest-pm', 'Rest', '15:00', '16:30', 'recovery'),
    b('mobility', 'Gentle mobility (optional)', '16:30', '16:40', 'recovery', { activity: 'mobility', window: { earliest: h('15:30'), latest: h('17:00') }, priority: 4 }),
    b('iftar', 'Break fast, fluids, meal (edit time)', '17:30', '18:30', 'meal'),
    b('mosque-pm', 'Prayer / mosque (edit times)', '18:30', '21:00', 'prayer'),
    b('en-micro', 'English micro-practice', '21:00', '21:10', 'language', { activity: 'lang-en', window: { earliest: h('21:00'), latest: h('21:30') }, minDuration: 5, priority: 3 }),
    b('sleep', 'Sleep opportunity', '21:45', '03:45', 'sleep', { fixed: true, protected: true }),
  ],
};

export const PRODUCTION: ScheduleTemplate = {
  id: 'production',
  name: 'Busy production day',
  description: 'Channel deadline: short workout, short study, 60-minute production block in a free window.',
  blocks: [
    b('fajr', 'Wake, mosque/prayer, personal time', '05:00', '06:00', 'prayer'),
    b('breakfast', 'Breakfast, hydration, get ready', '06:00', '06:15', 'meal'),
    b('ar-core', 'Arabic review (short)', '06:15', '06:30', 'language', { activity: 'lang-ar', window: { earliest: h('06:00'), latest: h('06:40') }, minDuration: 5, priority: 2 }),
    b('en-micro', 'English micro-practice', '06:30', '06:40', 'language', { activity: 'lang-en', window: { earliest: h('06:00'), latest: h('06:45') }, minDuration: 5, priority: 3 }),
    b('commute-am', 'Buffer / commute', '06:50', '07:00', 'commute'),
    b('office', 'Office (protected)', '07:00', '16:00', 'office'),
    b('snack', 'Light snack', '16:00', '16:05', 'meal'),
    b('workout', 'Short session (15–20 min)', '16:05', '16:25', 'training', { activity: 'workout', window: { earliest: h('16:05'), latest: h('16:30') }, minDuration: 10, priority: 2 }),
    b('shower', 'Shower / travel buffer', '16:45', '17:00', 'hygiene'),
    b('mosque-pm', 'Mosque/prayer and travel', '17:00', '20:00', 'prayer'),
    b('dinner', 'Dinner', '20:00', '20:20', 'meal'),
    b('channel', 'Production block', '20:20', '21:05', 'channel', { activity: 'channel', window: { earliest: h('16:05'), latest: h('20:25') }, minDuration: 30, priority: 1 }),
    b('plan', 'Plan tomorrow', '21:05', '21:15', 'planning', { activity: 'plan-tomorrow', window: { earliest: h('20:45'), latest: h('21:05') }, priority: 3 }),
    SLEEP,
  ],
};

export const DEFAULT_TEMPLATES: ScheduleTemplate[] = [WORKDAY, FRIDAY, DAY_OFF, LONG_WORKDAY, PRODUCTION, TRAVEL, RECOVERY_DAY, FASTING];

export interface ScheduleConfig {
  templates: ScheduleTemplate[];
  /** weekday (0=Sun) → template id */
  weekdayMap: Record<number, string>;
  /** date → template id */
  overrides: Record<string, string>;
}

export const DEFAULT_SCHEDULE: ScheduleConfig = {
  templates: DEFAULT_TEMPLATES,
  // Sunday–Thursday office, Friday template, Saturday office by default — editable in onboarding/settings.
  weekdayMap: { 0: 'workday', 1: 'workday', 2: 'workday', 3: 'workday', 4: 'workday', 5: 'friday', 6: 'workday' },
  overrides: {},
};
