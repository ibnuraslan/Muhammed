# PROJECT 121

A private, offline-first personal operating system for a 121-day self-development programme. It covers home strength training, posture and grooming, languages (English, Arabic, Urdu, Russian, Mandarin), daily scheduling, tasks, content-channel workflow, budget nutrition and progress reviews.

- **No backend, accounts, analytics, ads, AI services or paid infrastructure.**
- All user data is stored **only in the browser on your device** (IndexedDB).
- Works offline after the first load and installs as an app on Android.
- The public repository and website contain **code and generic content only**: no personal profile, health data or photos.

## Quick start (development)

```bash
cd project121
npm install
npm run dev          # http://localhost:5173
```

| Command | What it does |
|---|---|
| `npm run typecheck` | Strict TypeScript |
| `npm run lint` | ESLint |
| `npm test` | Unit + content validation tests (Vitest) |
| `npm run validate:content` | Content validator only (lessons, exercises, foods, sources) |
| `npm run build` | Production build into `dist/` |
| `npm run e2e` | Playwright end-to-end tests against `dist/` served under a sub-path (`/repo/`) |
| `npm run check` | typecheck + lint + tests + build |

Run `npm run build` before `npm run e2e`. In sandboxed environments that use an HTTP proxy, set `NO_PROXY=localhost`.

## Deploying free on GitHub Pages

The workflow `.github/workflows/project121-pages.yml` (at the repository root) builds, tests and deploys `project121/dist`.

1. In the GitHub repository, open **Settings → Pages → Build and deployment** and set **Source** to **GitHub Actions**.
2. Merge the code into `main` (or run the workflow manually from the **Actions** tab → *PROJECT 121 — test & deploy* → **Run workflow**).
3. The site appears at `https://<user>.github.io/<repo>/`.
4. The existing class-exercise pages from the repository root stay available under `/classes/`.

**Note:** switching Pages to the Actions source replaces whatever Pages currently serves from the branch. GitHub Pages sites are **public**; that is fine because no personal data is in the code. Your data never leaves your phone.

The build uses a relative base path (`./`) and hash routing (`#/today`), so the same build works under `/<repo>/`, at a domain root, or on a custom domain with no server configuration.

### Optional custom domain (later)

Follow GitHub's current docs: [Configuring a custom domain for your GitHub Pages site](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site). Enable **Enforce HTTPS** once the certificate is issued.

**Important:** browser storage belongs to one exact address (origin). Before moving from `github.io` to a custom domain, open **Settings → Data → Download backup** on the old address, then **Restore** it on the new one.

## Install on Android

1. Open the site in **Chrome**.
2. Tap **⋮ → Install app** (or **Add to Home screen**).
3. Launch it from the home-screen icon. After the first successful load it works in airplane mode.

Other browsers (including iOS Safari) can use it in a normal tab; installation features vary by browser.

## Privacy model (short)

- Data lives in IndexedDB for this site address only. It is **not encrypted**. Anyone using your unlocked phone and browser could see it, and clearing site data deletes it.
- Back up regularly: **Settings → Data**. Backups exclude photos and recordings unless you choose to include them. Optional password encryption uses the browser's Web Crypto API (PBKDF2 + AES-GCM).
- The service worker caches only the app's own static files, never your data or exports.
- See [PRIVACY.md](PRIVACY.md) for details.

## Architecture

- Vite + React 19 + strict TypeScript, plain CSS, no UI or state libraries.
- `src/domain/`: pure, tested logic (civil dates, programme, schedule solver, recurrence, scoring, SRS, progression, readiness, grocery maths, ICS, crypto).
- `src/storage/`: IndexedDB schema, migrations, in-memory mirror, backup and restore.
- `src/content/`: versioned bundled content: 51 exercises with original stick-figure animations, workout templates, 85 English + 85 Arabic + 24 Urdu + 24 Russian + 24 Mandarin lessons, foods, evidence sources and schedule templates.
- `src/features/`: screens (Today, Train, Learn, Plan, Progress, Nutrition, Settings).
- PWA via `vite-plugin-pwa` (Workbox precache, prompt-to-reload updates).

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for decisions and the data model, [CONTENT_SOURCES.md](CONTENT_SOURCES.md) for content provenance, and [CHANGELOG.md](CHANGELOG.md).

## Safety

Educational planning software only — not medical advice. The app makes no height-increase, jaw-reshaping or guaranteed-fluency claims. It includes a readiness gate with red-flag stop rules and never schedules make-up workouts or shortens sleep. Sources: **Settings → Evidence & Safety**.
