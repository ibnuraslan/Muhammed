# Content sources and licensing

All bundled content is **original material written for PROJECT 121** and released under the project licence (MIT). Nothing is copied from commercial courses or protected exercise media.

| Content | Location | Notes |
|---|---|---|
| 51 exercise records | `src/content/exercises/exercises.ts` | Original instructions; conservative ranges; safety and stop criteria. Linked references only where certain (NHS Live Well, CDC). |
| Exercise animations | `src/content/exercises/poses.ts`, `src/components/ExerciseFigure.tsx` | Original stick figures drawn with constant bone lengths (SVG); start/end stills for reduced motion. No GIFs or video. |
| Workout templates | `src/content/workouts/templates.ts` | Full Body A/B, Upper/Lower A/B, Posture & Mobility, Walk, Face & Grooming. |
| English course (85 lessons) | `src/content/languages/en/` | 17 weeks × 5 lessons: clarity, vocabulary, storytelling, work communication, persuasion, presentations, baseline repeat. |
| Arabic course (85 lessons) | `src/content/languages/ar/` | Gulf/Saudi colloquial focus with MSA noted per item; transliteration scheme documented in `ar/index.ts`. |
| Urdu, Russian, Mandarin (24 lessons each) | `src/content/languages/{ur,ru,zh}/` | Beginner tracks; script introductions; stress marks (Russian) and pinyin tone marks (Mandarin). |
| Foods | `src/content/food/foods.ts` | Approximate household-serving values rounded from USDA FoodData Central typical entries; shown as ranges. |
| Evidence & safety sources | `src/content/sources/sources.ts` | Cleveland Clinic, CDC, NHS, NIH ODS, FoodSafety.gov, GitHub Docs. |

## Review status

- The content validator (`npm run validate:content`) checks stable unique IDs, contiguous lesson order, valid prerequisites and review references, correct-answer records, roleplay links, script presence, and that every exercise has a matching figure.
- Language content was written carefully but has **not yet been proofread by native speakers**. Items flagged by the authors for a second look include a few colloquial Russian lines, some Urdu gendered forms, and Mandarin tone-sandhi spellings (dictionary vs spoken). Please report corrections.
- The app never evaluates pronunciation or speech automatically.

## Images

The app ships no photographs. The private reference board stores the user's own uploads in IndexedDB on their device only. Uploads are never bundled, deployed or logged.
