# Visual Storytelling & Retention Director: knowledge architecture

The director agent (`.claude/agents/visual-storytelling-director.md`) is the first stage of every production.

```
Voiceover script
  -> Visual Storytelling & Retention Director
     A research & comprehension -> B creative exploration -> C visual narrative architecture
     -> D detailed shot plan (17 fields/shot) -> E retention & continuity audit (revise, re-audit)
  -> Final Animation Production Plan  (plans/<Film>_PLAN.md)
  -> Blender production (build sessions follow the plan; LESSONS_LEARNED checks still apply)
```

## Files
| File | Purpose | Updated when |
|---|---|---|
| `VISUAL_INTELLIGENCE_DB.md` | Searchable technique principles (ID, tags, why it works, how to use it in our films, source) | after every reference analysis and every film |
| `DCU.md` | Da Kras Cinematic Universe: recurring characters, gags, mysteries, appearance log | after every film plan |
| `AUDIT_CHECKLIST.md` | Nine-layer review and the nine audit tests | when the client rejects something new |
| `templates/PRODUCTION_PLAN_TEMPLATE.md` | Structure of every plan | rarely |
| `templates/REFERENCE_ANALYSIS_TEMPLATE.md` | Structure of each reference-video analysis | rarely |
| `references/` | One analysis file per reference video, plus `INDEX.md` | per reference batch |
| `plans/` | One production plan per film | per script |

## Rules of the system
- Knowledge accumulates: read the DB and DCU before planning, and write back after.
- The client sends only the script (or VO). The director researches everything else itself.
- A plan is not final until Phase E passes. The build session gets the plan path in its brief.
- Reference library: the client will share a Google Drive folder. It needs a connector or download access in the
  session that analyses it. Until then, the DB is seeded from our own 100+ film history and general craft.
