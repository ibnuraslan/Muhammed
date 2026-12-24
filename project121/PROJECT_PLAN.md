# PROJECT 121 — implementation plan & decisions

## Goals
A working, mobile-first, offline PWA that gives a clear set of daily actions for each of 121 programme dates, respecting a fixed work and prayer schedule, a tight food budget and home-only training. It must be free to host (GitHub Pages) and store data on the device only.

## Stack & key decisions
| Decision | Why |
|---|---|
| Vite + React 19 + strict TS, plain CSS | Small dependency tree, predictable static build. |
| Hash routing, `base: './'` | Works under `/<repo>/`, at a root or on a custom domain without rewrites. |
| IndexedDB, write-through in-memory mirror | Data volumes are small; synchronous reads keep UI simple; one-transaction writes. |
| Derived task occurrences with idempotent keys `${templateId}@${date}` | Reloads, template edits and restores can never duplicate occurrences. |
| Civil-date integers (days-from-civil) | No UTC/DST off-by-one errors; "today" computed in the programme time zone. |
| Training level = min(phase by date, level by completed sessions, user hold) | Skipped days never jump difficulty. |
| Language lessons in a lazily loaded, precached chunk | Fast shell; all lessons are still offline. |
| vite-plugin-pwa (Workbox), prompt to reload | Well-tested precaching and safe updates. |
| Web Crypto PBKDF2 + AES-GCM for optional encrypted backups | Standard primitives; no custom crypto. |

## Assumptions (all editable in the app)
- Office days default to Sun–Thu + Sat, Friday uses a "Friday" template, non-office days use "Day off". Onboarding asks.
- Example times follow the brief (wake 05:00, office 07:00–16:00, evening mosque 17:00–20:00, sleep 21:15–05:00). Prayer times are never calculated.
- Default 3 strength sessions per rolling 7 days; 4 (upper/lower) is opt-in from week 3.
- Secondary languages join from week 5 (Urdu) and week 9 (Russian, Mandarin), only on days with free time.
- Meals count toward nothing in the daily score (an optional checklist), to avoid food-tracking pressure.
- A user task is "planned" if it existed before its date, or is recurring; tasks added on the day count as ad hoc (shown, not scored).
- The four reference photos are uploaded by the user on-device; they are never in the repository.

## Data model (see `src/storage/schema.ts` for the TypeScript types)
Singletons (`kv` store): `AppSettings`, `UserProfile`, `ProgrammeConfig`, `ScheduleConfig` (templates, weekday map, date overrides), `ProgressionStore`, grooming checklist, `MealPlan`, prices, active session id.

Collections (keyPath `id`): `tasks` (TaskTemplate), `occurrences` (TaskOccurrence; also system actions `sys:<kind>@<date>`), `sessions` (WorkoutLog with LoggedExercise and SetLog), `readiness`, `reviews` (SRS ReviewState), `attempts` (LessonAttempt with content revision), `media` (MediaMeta; blobs in a separate `blobs` store), `foodLogs`, `groceries`, `measurements`, `sleep`, `dailyReviews`, `weeklyReviews`, `channels`, `content` (ContentItem), `social`, `activity`.

## Daily composition
`computeDay()` (src/domain/daily.ts) takes plain data and returns the template, the solver output, the training plan, the lessons, the scored actions and the score. Today, Plan, Week preview, Progress calendar and Weekly review all use it.

## Milestones
1. Shell, onboarding, dates/programme, storage, Today, schedule and tasks ✔
2. Training content, animations, readiness gate, player, progression ✔
3. Nutrition, grooming/posture, reference board, progress ✔
4. Learn: five tracks, flashcards, roleplays, recordings; channels ✔
5. Weekly/final review, charts, backup/restore, privacy, PWA, CI deploy ✔
6. Verification: typecheck, lint, content validation, unit, e2e, screenshots ✔ (see README for commands)

## Known gaps / next steps
- Native-speaker proofreading of the non-English tracks.
- Background reminders need a push service, which this static app intentionally does not have. Use the .ics export.
- Optional extras (P2): more animations and lessons, extra themes.
