import { useMemo, useState } from 'react';
import { vocabIndex } from '../../app/content';
import { useToday } from '../../app/hooks';
import { BackLink } from '../../components/ui';
import { trackMeta } from '../../content/languages/meta';
import type { TrackId } from '../../content/types';
import { dueCards, review, type Grade } from '../../domain/srs';
import { store, useAppState } from '../../storage/store';
import { Target } from './LessonPlayer';

const CAP = 20;

/** Flashcards: reveal, then Again / Hard / Good / Easy. Session is capped. */
export default function ReviewSession({ track }: { track?: string }) {
  const s = useAppState();
  const { today } = useToday();
  const index = useMemo(() => vocabIndex(), []);
  // Freeze the queue at session start so grading doesn't reshuffle it.
  const [queue] = useState(() => dueCards(Object.values(store.getState().col.reviews), today, CAP, track).map((c) => c.id).filter((id) => index.has(id)));
  const [pos, setPos] = useState(0);
  const [shown, setShown] = useState(false);
  const [again, setAgain] = useState<string[]>([]);
  const [reverse, setReverse] = useState(false);

  const allIds = [...queue, ...again];
  const id = allIds[pos];
  const card = id ? index.get(id) : undefined;
  const state = id ? s.col.reviews[id] : undefined;

  const grade = async (g: Grade) => {
    if (!state) return;
    await store.put('reviews', review(state, g, today));
    if (g === 'again' && again.filter((x) => x === id).length < 1) setAgain([...again, id]);
    setShown(false);
    setPos(pos + 1);
  };

  if (!queue.length) {
    return (
      <div className="stack">
        <BackLink href="#/learn" label="Learn" />
        <div className="card">
          <h2>No cards due{track ? ` for ${trackMeta(track as TrackId).name}` : ''}</h2>
          <p className="muted">Cards are added when you complete lessons and come back on a schedule.</p>
        </div>
      </div>
    );
  }
  if (!card || !state) {
    return (
      <div className="stack">
        <BackLink href="#/learn" label="Learn" />
        <div className="card accent">
          <h2>Review done</h2>
          <p className="muted">
            {queue.length} cards reviewed. Remaining due cards (if any) wait for the next session — the queue is capped at {CAP} to keep it short.
          </p>
          <a className="btn primary" href="#/learn">
            Back to Learn
          </a>
        </div>
      </div>
    );
  }
  const t = card.lesson.track;
  const front = reverse ? <strong style={{ fontSize: '1.2rem' }}>{card.item.meaning}</strong> : <Target text={card.item.target} track={t} translit={undefined} big />;
  return (
    <div className="stack">
      <BackLink href="#/learn" label="Learn" />
      <div className="row between">
        <small className="muted">
          Card {pos + 1} of {allIds.length} · {trackMeta(t).name}
        </small>
        <label className="check" style={{ minHeight: 36 }}>
          <input type="checkbox" checked={reverse} onChange={(e) => setReverse(e.target.checked)} />
          English first
        </label>
      </div>
      <div className="card flashcard" aria-live="polite">
        {front}
        {shown && (
          <>
            <hr style={{ width: '100%' }} />
            {reverse ? <Target text={card.item.target} track={t} translit={card.item.translit} big /> : <>{card.item.translit && s.kv.settings.showTranslit && <span className="translit">{card.item.translit}</span>}<strong>{card.item.meaning}</strong></>}
            {card.item.example && (
              <small className="muted">
                <span lang={trackMeta(t).lang} dir={trackMeta(t).dir}>{card.item.example.target}</span> — {card.item.example.meaning}
              </small>
            )}
          </>
        )}
      </div>
      {!shown ? (
        <button type="button" className="btn primary big" onClick={() => setShown(true)}>
          Show answer
        </button>
      ) : (
        <div className="grid-2">
          <button type="button" className="btn" onClick={() => void grade('again')}>
            Again
          </button>
          <button type="button" className="btn" onClick={() => void grade('hard')}>
            Hard
          </button>
          <button type="button" className="btn" onClick={() => void grade('good')}>
            Good
          </button>
          <button type="button" className="btn primary" onClick={() => void grade('easy')}>
            Easy
          </button>
        </div>
      )}
      <small className="faint">Self-graded. “Again” shows the card once more at the end of this session and tomorrow.</small>
    </div>
  );
}
