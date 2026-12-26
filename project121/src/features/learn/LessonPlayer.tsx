import { useEffect, useMemo, useRef, useState } from 'react';
import { lessonById, lessonsByTrack } from '../../app/content';
import { useToday } from '../../app/hooks';
import { logActivity } from '../../app/actions';
import { navigate } from '../../app/router';
import { toast } from '../../components/Toast';
import { BackLink, Field, Icon, SectionTitle } from '../../components/ui';
import { trackMeta } from '../../content/languages/meta';
import type { Lesson, PracticeItem, RoleplayNode, TrackId, VocabItem } from '../../content/types';
import { countFillers, countWords, repeatedWords } from '../../domain/filler';
import { addDays } from '../../domain/date';
import { newReviewState } from '../../domain/srs';
import { nowIso, store, uid, useAppState } from '../../storage/store';
import { Recorder } from './Recorder';
import { canSpeak, isCorrect, shuffle, speak } from './util';

export function Target({ text, track, translit, big }: { text: string; track: TrackId; translit?: string; big?: boolean }) {
  const s = useAppState();
  const meta = trackMeta(track);
  return (
    <span className="stack-sm" style={{ gap: 2 }}>
      <span className="target" lang={meta.lang} dir={meta.dir} style={big ? undefined : { fontSize: meta.dir === 'rtl' ? '1.25rem' : '1.05rem' }}>
        {text}
      </span>
      {translit && s.kv.settings.showTranslit && <span className="translit">{translit}</span>}
    </span>
  );
}

function SpeakButton({ text, track }: { text: string; track: TrackId }) {
  const lang = trackMeta(track).lang;
  if (!canSpeak(lang)) return null;
  return (
    <button type="button" className="icon-btn" aria-label="Play with your device’s voice (if installed)" title="Device voice (not a pronunciation check)" onClick={() => speak(text, lang)}>
      🔊
    </button>
  );
}

function VocabCard({ v, track }: { v: VocabItem; track: TrackId }) {
  const s = useAppState();
  const fav = s.kv.settings.favoritePhrases.includes(v.id);
  return (
    <div className="list-item" style={{ alignItems: 'flex-start' }}>
      <div className="main stack-sm">
        <div className="row wrap" style={{ justifyContent: 'space-between' }}>
          <Target text={v.target} track={track} translit={v.translit} />
          <span className="row">
            <SpeakButton text={v.target} track={track} />
            <button
              type="button"
              className="icon-btn"
              aria-pressed={fav}
              aria-label={fav ? 'Remove from favourites' : 'Add to favourites'}
              onClick={() => void store.setKV('settings', { ...s.kv.settings, favoritePhrases: fav ? s.kv.settings.favoritePhrases.filter((x) => x !== v.id) : [...s.kv.settings.favoritePhrases, v.id] })}
            >
              {fav ? '★' : '☆'}
            </button>
          </span>
        </div>
        <div>
          <strong>{v.meaning}</strong> {v.register && v.register !== 'neutral' && <span className="badge">{v.register === 'gulf' ? 'Gulf/Saudi' : v.register === 'msa' ? 'MSA' : v.register}</span>}
        </div>
        {v.dialectNote && <small className="muted">{v.dialectNote}</small>}
        {v.pronunciation && <small className="faint">Pronunciation: {v.pronunciation}</small>}
        {v.example && (
          <div className="card tight" style={{ background: 'var(--surface-2)' }}>
            <Target text={v.example.target} track={track} translit={v.example.translit} />
            <small className="muted">{v.example.meaning}</small>
          </div>
        )}
      </div>
    </div>
  );
}

function Practice({ item, ignore, onResult }: { item: PracticeItem; ignore: boolean; onResult: (id: string, ok: boolean | null) => void }) {
  const [picked, setPicked] = useState<number | null>(null);
  const [typed, setTyped] = useState('');
  const [checked, setChecked] = useState<boolean | null>(null);
  const [revealed, setRevealed] = useState(false);
  const [matches, setMatches] = useState<Record<number, string>>({});
  const seed = useMemo(() => item.id.split('').reduce((a, c) => a + c.charCodeAt(0), 0), [item.id]);
  const rights = useMemo(() => (item.kind === 'match' ? shuffle(item.pairs.map((p) => p.right), seed) : []), [item, seed]);

  if (item.kind === 'mcq') {
    return (
      <div className="stack-sm">
        <p style={{ fontWeight: 600 }}>{item.prompt}</p>
        <div className="stack-sm">
          {item.options.map((o, i) => {
            const state = picked === null ? '' : i === item.answerIndex ? 'answer-ok' : picked === i ? 'answer-bad' : '';
            return (
              <button
                key={i}
                type="button"
                className="btn"
                style={{ justifyContent: 'flex-start', whiteSpace: 'normal', textAlign: 'left', height: 'auto', padding: '8px 12px' }}
                disabled={picked !== null}
                aria-pressed={picked === i}
                onClick={() => {
                  setPicked(i);
                  onResult(item.id, i === item.answerIndex);
                }}
              >
                <span className={state}>{o}</span>
                {picked !== null && i === item.answerIndex && <span className="sr-only"> (correct answer)</span>}
              </button>
            );
          })}
        </div>
        {picked === null && (
          <button type="button" className="btn ghost small" onClick={() => { setPicked(-1); onResult(item.id, false); }}>
            I don’t know
          </button>
        )}
        {picked !== null && (
          <p className={picked === item.answerIndex ? 'answer-ok' : 'answer-bad'} role="status">
            {picked === item.answerIndex ? 'Correct.' : `Answer: ${item.options[item.answerIndex]}.`} {item.explanation}
          </p>
        )}
      </div>
    );
  }
  if (item.kind === 'typed') {
    return (
      <form
        className="stack-sm"
        onSubmit={(e) => {
          e.preventDefault();
          const ok = isCorrect(typed, item.answers, ignore);
          setChecked(ok);
          onResult(item.id, ok);
        }}
      >
        <p style={{ fontWeight: 600 }}>{item.prompt}</p>
        <input type="text" value={typed} onChange={(e) => setTyped(e.target.value)} aria-label="Your answer" autoCapitalize="off" autoCorrect="off" spellCheck={false} disabled={checked !== null || revealed} />
        {item.hint && checked === null && <small className="faint">Hint: {item.hint}</small>}
        {checked === null && !revealed ? (
          <div className="row">
            <button type="submit" className="btn small" disabled={!typed.trim()}>
              Check
            </button>
            <button type="button" className="btn ghost small" onClick={() => { setRevealed(true); onResult(item.id, false); }}>
              I don’t know
            </button>
          </div>
        ) : (
          <p className={checked ? 'answer-ok' : 'answer-bad'} role="status">
            {checked ? 'Correct.' : 'Accepted answers:'} {!checked && item.answers.join(' / ')} {item.explanation}
          </p>
        )}
      </form>
    );
  }
  if (item.kind === 'match') {
    const done = checked !== null;
    return (
      <div className="stack-sm">
        <p style={{ fontWeight: 600 }}>{item.prompt}</p>
        {item.pairs.map((p, i) => (
          <div key={i} className="row wrap">
            <span style={{ flex: '1 1 120px' }}>{p.left}</span>
            <select aria-label={`Match for ${p.left}`} value={matches[i] ?? ''} disabled={done} onChange={(e) => setMatches({ ...matches, [i]: e.target.value })} style={{ flex: '1 1 140px' }}>
              <option value="">Choose…</option>
              {rights.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
            {done && <span className={matches[i] === p.right ? 'answer-ok' : 'answer-bad'}>{matches[i] === p.right ? '✓' : `→ ${p.right}`}</span>}
          </div>
        ))}
        {!done && (
          <button
            type="button"
            className="btn small"
            onClick={() => {
              const ok = item.pairs.every((p, i) => matches[i] === p.right);
              setChecked(ok);
              onResult(item.id, ok);
            }}
          >
            Check
          </button>
        )}
      </div>
    );
  }
  // selfcheck
  return (
    <div className="stack-sm">
      <p style={{ fontWeight: 600 }}>{item.prompt}</p>
      <textarea value={typed} onChange={(e) => setTyped(e.target.value)} aria-label="Your answer (for your own review)" />
      {!revealed ? (
        <button type="button" className="btn small" onClick={() => setRevealed(true)}>
          Show model answer
        </button>
      ) : (
        <div className="card tight stack-sm">
          <small className="muted">Model answer</small>
          <span style={{ whiteSpace: 'pre-wrap' }}>{item.modelAnswer}</span>
          <small className="faint">Self-review: this isn’t automatically marked.</small>
          <div className="row">
            <button type="button" className="btn small" aria-pressed={checked === true} onClick={() => { setChecked(true); onResult(item.id, true); }}>
              Close enough
            </button>
            <button type="button" className="btn small" aria-pressed={checked === false} onClick={() => { setChecked(false); onResult(item.id, null); }}>
              Not yet
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function Roleplay({ nodes, track }: { nodes: RoleplayNode[]; track: TrackId }) {
  const [cur, setCur] = useState<string | null>(nodes[0]?.id ?? null);
  const [feedback, setFeedback] = useState<{ text: string; ok: boolean } | null>(null);
  const [log, setLog] = useState<string[]>([]);
  const node = nodes.find((n) => n.id === cur);
  if (!nodes.length) return null;
  return (
    <div className="stack-sm">
      <small className="faint">Pre-written practice dialogue — not a live AI. Read your choice aloud.</small>
      {log.map((l, i) => (
        <div key={i} className="faint" style={{ fontSize: '0.85rem' }}>
          {l}
        </div>
      ))}
      {node ? (
        <div className="card tight stack-sm">
          <small className="muted">{node.speaker}</small>
          <Target text={node.target} track={track} translit={node.translit} />
          <small className="muted">{node.meaning}</small>
          <div className="stack-sm">
            {node.choices.map((c, i) => (
              <button
                key={i}
                type="button"
                className="btn"
                style={{ justifyContent: 'flex-start', textAlign: 'left', whiteSpace: 'normal', height: 'auto', padding: '8px 12px' }}
                onClick={() => {
                  setFeedback({ text: c.feedback, ok: c.ok });
                  setLog([...log, `${node.speaker}: ${node.meaning} → You: ${c.meaning}`]);
                  if (c.ok || c.next !== node.id) setCur(c.next);
                }}
              >
                <span className="stack-sm" style={{ gap: 0 }}>
                  <Target text={c.text} track={track} translit={c.translit} />
                  <small className="muted">{c.meaning}</small>
                </span>
              </button>
            ))}
          </div>
        </div>
      ) : (
        <p className="answer-ok">Conversation complete.</p>
      )}
      {feedback && (
        <p className={feedback.ok ? 'answer-ok' : 'answer-bad'} role="status">
          {feedback.ok ? '✓ ' : 'Try this: '}
          {feedback.text}
        </p>
      )}
      <button type="button" className="btn ghost small" onClick={() => { setCur(nodes[0].id); setFeedback(null); setLog([]); }}>
        Restart roleplay
      </button>
    </div>
  );
}

function SpeakingTimer({ seconds }: { seconds: number }) {
  const [end, setEnd] = useState<number | null>(null);
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    if (!end) return;
    const t = setInterval(() => setNow(Date.now()), 250);
    return () => clearInterval(t);
  }, [end]);
  const left = end ? Math.max(0, Math.ceil((end - now) / 1000)) : seconds;
  return (
    <div className="row">
      <span className="big-num" style={{ fontSize: '1.6rem' }} aria-live="off">
        {Math.floor(left / 60)}:{String(left % 60).padStart(2, '0')}
      </span>
      <button type="button" className="btn small" onClick={() => setEnd(end && left > 0 ? null : Date.now() + seconds * 1000)}>
        {end && left > 0 ? 'Stop' : `Start ${seconds}s`}
      </button>
    </div>
  );
}

const DEFAULT_SELF_REVIEW = ['My main idea was clear', 'I finished my sentences', 'I used pauses instead of fillers', 'I tried a new word or phrase', 'I felt reasonably confident'];

export default function LessonPlayer({ id }: { id: string }) {
  const s = useAppState();
  const { today } = useToday();
  const lesson = lessonById(id);
  const opened = useRef(Date.now());
  const [results, setResults] = useState<Record<string, boolean | null>>({});
  const [selfReview, setSelfReview] = useState<string[]>([]);
  const [notes, setNotes] = useState('');
  const [transcript, setTranscript] = useState('');
  const [rewrite, setRewrite] = useState('');
  const [showSample, setShowSample] = useState(false);
  const [confidence, setConfidence] = useState<number | null>(null);
  const [writing, setWriting] = useState('');

  if (!lesson) {
    return (
      <div className="card">
        <h2>Lesson not found</h2>
        <a className="btn" href="#/learn">
          Learn
        </a>
      </div>
    );
  }
  const meta = trackMeta(lesson.track);
  const trackLessons = lessonsByTrack()[lesson.track];
  const idx = trackLessons.findIndex((l) => l.id === lesson.id);
  const prevLesson = idx > 0 ? trackLessons[idx - 1] : undefined;
  const nextLessonItem = idx >= 0 && idx < trackLessons.length - 1 ? trackLessons[idx + 1] : undefined;
  const attempts = Object.values(s.col.attempts).filter((a) => a.lessonId === lesson.id && a.completedAt);
  const bookmarked = s.kv.settings.bookmarkedLessons.includes(lesson.id);
  const scored = Object.values(results).filter((r) => r !== null);
  const correct = scored.filter(Boolean).length;
  const fillers = lesson.track === 'en' && transcript.trim() ? countFillers(transcript, s.kv.settings.fillerPhrases).filter((f) => f.count > 0) : [];
  const repeats = lesson.track === 'en' && transcript.trim() ? repeatedWords(transcript) : [];

  const complete = async () => {
    const minutes = Math.max(1, Math.round((Date.now() - opened.current) / 60000));
    await store.put('attempts', {
      id: uid('att'), lessonId: lesson.id, track: lesson.track, revision: lesson.revision, date: today, startedAt: new Date(opened.current).toISOString(), completedAt: nowIso(),
      minutes, correct, total: scored.length, selfReview, notes: [notes, writing && `Writing: ${writing}`, rewrite && `Rewrite: ${rewrite}`].filter(Boolean).join('\n'), transcript, confidence, updatedAt: nowIso(),
    });
    const existing = s.col.reviews;
    const newCards = [...lesson.vocab.map((v) => v.id), ...lesson.reviewIds]
      .filter((cid) => !existing[cid])
      .map((cid) => ({ ...newReviewState(cid, lesson.track, today), due: addDays(today, 1) }));
    await store.putMany('reviews', newCards);
    logActivity(`Lesson completed: ${meta.name} ${lesson.order} — ${lesson.title}`, today);
    toast(`Lesson complete. ${newCards.length} new flashcards scheduled.`);
    navigate('/learn');
  };

  return (
    <div className="stack">
      <BackLink href={`#/learn/track/${lesson.track}`} label={meta.name} />
      <div>
        <span className="eyebrow">
          {meta.name} · Lesson {lesson.order} of {trackLessons.length}
        </span>
        <h1>{lesson.title}</h1>
        <p className="muted">
          {lesson.topic} · Week {lesson.week} · {lesson.minutes} min · {lesson.level}
        </p>
      </div>
      <div className="row wrap">
        {attempts.length > 0 && <span className="badge accent">Completed {attempts.length}×</span>}
        <button type="button" className="btn small ghost" aria-pressed={bookmarked} onClick={() => void store.setKV('settings', { ...s.kv.settings, bookmarkedLessons: bookmarked ? s.kv.settings.bookmarkedLessons.filter((x) => x !== lesson.id) : [...s.kv.settings.bookmarkedLessons, lesson.id] })}>
          {bookmarked ? '★ Bookmarked' : '☆ Bookmark'}
        </button>
        {(lesson.track === 'ar' || lesson.track === 'ur' || lesson.track === 'ru' || lesson.track === 'zh') && (
          <label className="check" style={{ minHeight: 36 }}>
            <input type="checkbox" checked={s.kv.settings.showTranslit} onChange={(e) => void store.setKV('settings', { ...s.kv.settings, showTranslit: e.target.checked })} />
            Show {lesson.track === 'zh' ? 'pinyin' : 'transliteration'}
          </label>
        )}
      </div>

      <div className="card stack-sm">
        <strong>Goal: {lesson.objective}</strong>
        <p>{lesson.explanation}</p>
        {lesson.grammarNote && (
          <p className="muted">
            <strong>Note:</strong> {lesson.grammarNote}
          </p>
        )}
      </div>

      <SectionTitle title={lesson.track === 'en' ? 'Key phrases' : 'Vocabulary'} />
      <div className="card list">
        {lesson.vocab.map((v) => (
          <VocabCard key={v.id} v={v} track={lesson.track} />
        ))}
      </div>

      {lesson.english && (
        <>
          <SectionTitle title="Say it more clearly" />
          <div className="card stack-sm">
            {lesson.english.examples.map((e, i) => (
              <div key={i} className="stack-sm" style={{ borderBottom: '1px solid var(--border)', paddingBottom: 8 }}>
                <span className="faint">Before: “{e.weak}”</span>
                <span>
                  <strong>Clearer:</strong> “{e.better}”
                </span>
                <small className="muted">{e.note}</small>
              </div>
            ))}
          </div>
          <SectionTitle title="Read aloud" />
          <div className="card stack-sm">
            <p style={{ fontSize: '1.08rem', lineHeight: 1.7 }}>{lesson.english.readAloud.split(' / ').map((seg, i, arr) => (
              <span key={i}>
                {seg}
                {i < arr.length - 1 && <span className="faint" aria-label="pause"> ⏸ </span>}
              </span>
            ))}</p>
            <small className="faint">⏸ = a comfortable pause. Pauses sound confident.</small>
          </div>
          <SectionTitle title="Rewrite" />
          <div className="card stack-sm">
            <p className="faint">“{lesson.english.rewrite.original}”</p>
            <textarea value={rewrite} onChange={(e) => setRewrite(e.target.value)} aria-label="Your clearer version" placeholder="Write a clearer version that keeps the meaning" />
            {!showSample ? (
              <button type="button" className="btn small" onClick={() => setShowSample(true)}>
                Show a sample rewrite
              </button>
            ) : (
              <p>
                <strong>Sample:</strong> {lesson.english.rewrite.sample}
              </p>
            )}
          </div>
        </>
      )}

      {lesson.dialogue && lesson.dialogue.length > 0 && (
        <>
          <SectionTitle title="Dialogue" />
          <div className="card dialogue">
            {lesson.dialogue.map((d, i) => (
              <div key={i} className="line">
                <div className="sp">{d.speaker}</div>
                <div className="row" style={{ justifyContent: 'space-between' }}>
                  <Target text={d.target} track={lesson.track} translit={d.translit} />
                  <SpeakButton text={d.target} track={lesson.track} />
                </div>
                {lesson.track !== 'en' && <small className="muted">{d.meaning}</small>}
              </div>
            ))}
          </div>
        </>
      )}

      <SectionTitle title="Practice" action={scored.length ? <span className="muted">{correct}/{scored.length} checked correct</span> : undefined} />
      <div className="stack">
        {lesson.practice.map((p) => (
          <div key={p.id} className="card">
            <Practice item={p} ignore={s.kv.settings.ignoreDiacritics} onResult={(pid, ok) => setResults((r) => ({ ...r, [pid]: ok }))} />
          </div>
        ))}
      </div>

      {lesson.roleplay && lesson.roleplay.length > 0 && (
        <>
          <SectionTitle title="Roleplay" />
          <div className="card">
            <Roleplay nodes={lesson.roleplay} track={lesson.track} />
          </div>
        </>
      )}

      <SectionTitle title="Speak" />
      <div className="card stack">
        <p>{lesson.speaking.prompt}</p>
        <SpeakingTimer seconds={lesson.speaking.seconds} />
        <Recorder lessonId={lesson.id} label={`${meta.name} ${lesson.order}`} />
        {lesson.track === 'en' && (
          <Field label="Optional: type what you said (for your own review)" hint="The counts below are a simple text heuristic, not speech analysis or a judgement of your speaking.">
            <textarea value={transcript} onChange={(e) => setTranscript(e.target.value)} />
          </Field>
        )}
        {lesson.track === 'en' && transcript.trim() && (
          <div className="card tight stack-sm">
            <small className="muted">{countWords(transcript)} words typed.</small>
            {s.kv.settings.trackFillers ? (
              fillers.length ? (
                <small>Filler phrases you chose to watch: {fillers.map((f) => `“${f.phrase}” ×${f.count}`).join(', ')}</small>
              ) : (
                <small>None of the phrases you chose to watch appear.</small>
              )
            ) : (
              <small className="faint">Filler counting is off (turn on in Settings if it’s useful to you).</small>
            )}
            {repeats.length > 0 && <small className="faint">Most repeated words: {repeats.map((r) => `${r.phrase} ×${r.count}`).join(', ')} — try a synonym next time if it helps.</small>}
          </div>
        )}
        <fieldset style={{ border: 0, padding: 0 }}>
          <legend className="muted" style={{ fontSize: '0.85rem', fontWeight: 600 }}>
            Self-review
          </legend>
          {[...DEFAULT_SELF_REVIEW, ...(lesson.english?.selfReview ?? [])].map((c) => (
            <label key={c} className="check">
              <input type="checkbox" checked={selfReview.includes(c)} onChange={() => setSelfReview(selfReview.includes(c) ? selfReview.filter((x) => x !== c) : [...selfReview, c])} />
              {c}
            </label>
          ))}
        </fieldset>
        <Field label="Confidence today (optional, 1–5)">
          <div className="seg" role="group" aria-label="Confidence">
            {[1, 2, 3, 4, 5].map((n) => (
              <button key={n} type="button" aria-pressed={confidence === n} onClick={() => setConfidence(confidence === n ? null : n)}>
                {n}
              </button>
            ))}
          </div>
        </Field>
      </div>

      {lesson.writing && (
        <>
          <SectionTitle title="Write" />
          <div className="card stack-sm">
            <p>{lesson.writing}</p>
            <textarea value={writing} onChange={(e) => setWriting(e.target.value)} aria-label="Writing practice" dir={lesson.track === 'ar' || lesson.track === 'ur' ? 'auto' : undefined} />
          </div>
        </>
      )}

      <SectionTitle title="Real-life challenge (optional)" />
      <div className="card">
        <p style={{ margin: 0 }}>{lesson.realLife}</p>
      </div>

      <Field label="Notes">
        <textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
      </Field>
      <div className="action-bar">
        {prevLesson ? (
          <a className="icon-btn" href={`#/learn/lesson/${prevLesson.id}`} aria-label={`Previous lesson: ${prevLesson.title}`}>
            <Icon name="back" />
          </a>
        ) : (
          <span className="icon-btn" aria-hidden style={{ opacity: 0.35 }}>
            <Icon name="back" />
          </span>
        )}
        <button type="button" className="btn primary" onClick={() => void complete()}>
          <Icon name="check" /> Complete lesson
        </button>
        {nextLessonItem ? (
          <a className="icon-btn" href={`#/learn/lesson/${nextLessonItem.id}`} aria-label={`Next lesson: ${nextLessonItem.title}`}>
            <Icon name="next" />
          </a>
        ) : (
          <span className="icon-btn" aria-hidden style={{ opacity: 0.35 }}>
            <Icon name="next" />
          </span>
        )}
      </div>
      <small className="faint">
        {lesson.source} · {lesson.license} · revision {lesson.revision}
      </small>
    </div>
  );
}

export type { Lesson };
