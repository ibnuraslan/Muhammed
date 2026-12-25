import { lessonById, lessonsByTrack } from '../../app/content';
import { useDayPlan, useToday } from '../../app/hooks';
import { Icon, SectionTitle, Toggle } from '../../components/ui';
import { TRACKS } from '../../content/languages/meta';
import type { TrackId } from '../../content/types';
import { completedLessonIds, nextLesson, trackActive } from '../../domain/daily';
import { dueCount } from '../../domain/srs';
import { store, useAppState } from '../../storage/store';

export default function LearnPage() {
  const s = useAppState();
  const { today } = useToday();
  const plan = useDayPlan(today);
  const attempts = Object.values(s.col.attempts).filter((a) => a.completedAt);
  const done = completedLessonIds(attempts);
  const reviews = Object.values(s.col.reviews);
  const all = lessonsByTrack();
  const settings = s.kv.settings;

  const togglePause = (t: TrackId) =>
    void store.setKV('settings', { ...settings, langPaused: settings.langPaused.includes(t) ? settings.langPaused.filter((x) => x !== t) : [...settings.langPaused, t] });
  const move = (t: TrackId, dir: -1 | 1) => {
    const p = [...settings.langPriority];
    const i = p.indexOf(t), j = i + dir;
    if (j < 0 || j >= p.length) return;
    [p[i], p[j]] = [p[j], p[i]];
    void store.setKV('settings', { ...settings, langPriority: p });
  };
  const ordered = [...TRACKS].sort((a, b) => settings.langPriority.indexOf(a.id) - settings.langPriority.indexOf(b.id));
  const todays = (['ar', 'en', plan.secondaryTrack] as (TrackId | null)[]).filter((t): t is TrackId => !!t && !!plan.lessons[t]);
  const bookmarks = settings.bookmarkedLessons.map((id) => lessonById(id)).filter(Boolean);

  return (
    <div className="stack">
      <div>
        <span className="eyebrow">Five tracks · English & Arabic daily</span>
        <h1>Learn</h1>
      </div>
      <SectionTitle title="Today" />
      <div className="card stack-sm">
        {todays.length === 0 && <p className="muted">No language work scheduled today. Any lesson below is available anytime.</p>}
        {todays.map((t) => {
          const l = plan.lessons[t]!;
          const doneToday = attempts.some((a) => a.lessonId === l.id && a.date === today);
          return (
            <a key={t} className="list-item" href={`#/learn/lesson/${l.id}`} style={{ color: 'inherit', textDecoration: 'none' }}>
              <div className="main">
                <div className="t">
                  {TRACKS.find((x) => x.id === t)!.name}: {l.title} {doneToday && <span className="badge accent">done</span>}
                </div>
                <div className="s">
                  Lesson {l.order} · {l.minutes} min · {l.topic}
                </div>
              </div>
              <Icon name="next" />
            </a>
          );
        })}
        <a className="btn" href="#/learn/review">
          Flashcard review · {dueCount(reviews, today)} due
        </a>
      </div>

      <SectionTitle title="Tracks" />
      <div className="stack-sm">
        {ordered.map((t, i) => {
          const lessons = all[t.id];
          const n = lessons.filter((l) => done.has(l.id)).length;
          const minutes = attempts.filter((a) => a.track === t.id).reduce((m, a) => m + a.minutes, 0);
          const next = nextLesson(lessons, done);
          const active = trackActive(settings, s.kv.profile, t.id);
          const started = (settings.langStartWeek[t.id] ?? 1) <= (plan.position.kind === 'day' ? plan.position.week : 1);
          return (
            <div key={t.id} className="card">
              <div className="row between">
                <a href={`#/learn/track/${t.id}`} style={{ color: 'inherit', textDecoration: 'none' }} className="grow">
                  <strong>{t.name}</strong>{' '}
                  <span lang={t.lang} dir={t.dir} className="muted">
                    {t.native}
                  </span>
                  <br />
                  <small className="muted">{t.role}</small>
                </a>
                <div className="row">
                  <button type="button" className="icon-btn" aria-label={`Raise ${t.name} priority`} disabled={i === 0} onClick={() => move(t.id, -1)}>
                    <Icon name="up" />
                  </button>
                  <button type="button" className="icon-btn" aria-label={`Lower ${t.name} priority`} disabled={i === ordered.length - 1} onClick={() => move(t.id, 1)}>
                    <Icon name="down" />
                  </button>
                </div>
              </div>
              <div className="row wrap" style={{ marginTop: 6, fontSize: '0.85rem' }}>
                <span className="badge">{n}/{lessons.length} lessons</span>
                <span className="badge">{minutes} min practised</span>
                <span className="badge">{dueCount(reviews, today, t.id)} due</span>
                {!active && <span className="badge warm">paused</span>}
                {active && !started && (t.id === 'ur' || t.id === 'ru' || t.id === 'zh') && <span className="badge">rotation from week {settings.langStartWeek[t.id]}</span>}
              </div>
              <div className="row wrap" style={{ marginTop: 6 }}>
                {next && (
                  <a className="btn small wrap" href={`#/learn/lesson/${next.id}`}>
                    {n ? 'Continue' : 'Preview'}: {next.title}
                  </a>
                )}
                <Toggle checked={!settings.langPaused.includes(t.id)} onChange={() => togglePause(t.id)} label="Active" />
              </div>
              {(t.id === 'ur' || t.id === 'ru' || t.id === 'zh') && (
                <label className="row" style={{ fontSize: '0.85rem' }}>
                  Join rotation from week
                  <input
                    type="number"
                    min={1}
                    max={18}
                    style={{ width: 80 }}
                    value={settings.langStartWeek[t.id]}
                    onChange={(e) => void store.setKV('settings', { ...settings, langStartWeek: { ...settings.langStartWeek, [t.id]: Math.max(1, Math.min(18, Number(e.target.value) || 1)) } })}
                  />
                </label>
              )}
            </div>
          );
        })}
      </div>
      <small className="faint">No proficiency scores are shown — the app can’t assess speaking. Counts are lessons, minutes and review cards only. English and Arabic come first when time is short; secondary tracks only join on days with real free time.</small>

      {bookmarks.length > 0 && (
        <>
          <SectionTitle title="Bookmarked lessons" />
          <div className="card list">
            {bookmarks.map((l) => (
              <a key={l!.id} className="list-item" href={`#/learn/lesson/${l!.id}`} style={{ color: 'inherit', textDecoration: 'none' }}>
                <span className="main t">{l!.title}</span>
                <Icon name="next" />
              </a>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
