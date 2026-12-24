# Privacy

PROJECT 121 is a static website that runs entirely in your browser.

## What is stored, and where

Everything you enter is saved in your browser's IndexedDB storage, for this site address only:

- programme settings, schedule templates, tasks and completions
- training sessions, readiness check answers, lesson attempts and flashcard schedules
- meal checklist, grocery list and prices
- optional notes, sleep logs and measurements, private health reminders
- optional photos and voice recordings (only after you enable them)

A tiny theme preference (`p121-theme`) is kept in `localStorage` so the first paint uses the right colours.

## What is never done

- No data is sent to any server. The app makes no network requests except for its own files (and only for the first load and updates).
- No accounts, cookies for tracking, analytics, ads, error reporting services, AI services or remote transcription.
- No access to camera, microphone or notifications unless you explicitly start that feature.
- Photos are never analysed (no face measurement, attractiveness or body-fat estimation, no predicted transformations).

## Limits you should know

- Browser storage is **not encrypted**. Anyone who uses your unlocked phone and browser can open the app and see your data.
- The browser or operating system may clear storage (for example when space is low or site data is cleared). Back up regularly.
- Storage is tied to one address. Moving to another address (such as a custom domain) needs backup and restore.
- There is no automatic cross-device sync.

## Backups

- **Settings → Data → Download backup** creates a JSON file on your device. By default it **excludes** photos and recordings.
- Optional password encryption uses PBKDF2-SHA-256 (310,000 iterations) and AES-256-GCM from the browser's Web Crypto API. If you lose the password, the file cannot be recovered.
- Restore validates the whole file first and applies it in one transaction, so a corrupt file never overwrites your data. You choose between merge and replace.
- **Settings → Data → Delete all local data** removes everything.

## For developers

Never commit personal data, screenshots containing personal data, exports or reference photos. `.gitignore` excludes `private/` and `*.p121backup.json`. The CI workflow fails if photo files appear in the build output.
