import { useMemo, useState } from 'react';
import { moveOccurrence, skipAction, toggleAction, unskipAction } from '../../app/actions';
import { useDayPlan, useToday } from '../../app/hooks';
import { navigate, useRoute } from '../../app/router';
import { TaskEditor } from '../../components/TaskEditor';
import { CatDot, Field, Icon, Meter, SectionTitle, Segmented, Sheet, Tick } from '../../components/ui';
import { challengeForDay } from '../../content/social';
import type { DayAction, DayPlan } from '../../domain/daily';
import { MVD_SUFFIX } from '../../domain/daily';
import { addDays, formatDuration, formatHM, formatHuman, isValidDate, weekday, type CivilDate } from '../../domain/date';
import { blockAt, nextBlockAfter, type PlacedBlock } from '../../domain/schedule';
import { dueCount } from '../../domain/srs';
import { carryForwardCandidates } from '../../domain/tasks';
import { foodById } from '../../content/food/foods';
import { nowIso, store, useAppState } from '../../storage/store';
import type { FoodLog, MealSlot } from '../../storage/schema';
import { useOccurrenceMap } from '../../app/hooks';
import { trackMeta } from '../../content/languages/meta';

function stateLabel(a: DayAction): string {
  if (a.state === 'done') return 'Done';
  if (a.state === 'excused') return 'Skipped';
  if (a.state === 'rest') return 'Rest';
  return 'To do';
}

export function ActionRow({ a, date, onMore }: { a: DayAction; date: CivilDate; onMore: (a: DayAction) => void }) {
  const done = a.state === 'done';
  const auto = a.kind === 'workout' || a.kind.startsWith('lang');
  return (
    <div className={`list-item ${done ? 'done' : ''}`}>
      {a.state === 'rest' ? (
        <span className="tick" aria-hidden>
          <span className="box" style={{ borderStyle: 'dotted' }} />
        </span>
      ) : (
        <Tick checked={done} mixed={a.state === 'excused'} label={`${done ? 'Mark not done' : 'Mark done'}: ${a.title}`} onChange={() => (a.state === 'excused' ? void unskipAction(a) : void toggleAction(a, date))} />
      )}
      <a className="main" href={a.route}>
        <div className="t">{a.title}</div>
        <div className="s row wrap" style={{ gap: 6 }}>
          <CatDot cat={a.category} />
          {a.time !== null && <span>{formatHM(a.time)}</span>}
          {a.durationMin ? <span>{formatDuration(a.durationMin)}</span> : null}
          {a.detail && <span>{a.detail}</span>}
          {!a.planned && <span className="badge">optional</span>}
          {a.state === 'excused' && <span className="badge">skipped{a.task?.occurrence?.skipReason ? `: ${a.task.occurrence.skipReason}` : ''}</span>}
          {a.state === 'rest' && <span className="badge accent">rest counts</span>}
          {auto && a.state === 'open' && <span className="faint">auto-ticks when finished</span>}
        </div>
      </a>
      {a.state !== 'rest' && (
        <button type="button" className="icon-btn" aria-label={`More options: ${a.title}`} onClick={() => onMore(a)}>
          <Icon name="more" />
        </button>
      )}
    </div>
  );
}

export function ActionMenu({ a, date, onClose, onEdit }: { a: DayAction; date: CivilDate; onClose: () => void; onEdit?: () => void }) {
  const [reason, setReason] = useState('');
  const [moveTo, setMoveTo] = useState(addDays(date, 1));
  return (
    <Sheet title={a.title} onClose={onClose}>
      <div className="stack">
        <p className="muted">Status: {stateLabel(a)}</p>
        <div className="row wrap">
          <a className="btn" href={a.route} onClick={onClose}>
            Open
          </a>
          {a.task && onEdit && (
            <button type="button" className="btn" onClick={onEdit}>
              Edit
            </button>
          )}
        </div>
        <Field label="Skip with a reason (optional) — skipped items are left out of the day’s score">
          <input type="text" value={reason} placeholder="e.g. unwell, travel, not needed today" onChange={(e) => setReason(e.target.value)} />
        </Field>
        <button
          type="button"
          className="btn"
          onClick={() => {
            void skipAction(a, reason, date);
            onClose();
          }}
        >
          Skip this occurrence
        </button>
        {a.task && (
          <>
            <hr />
            <Field label="Move this occurrence to">
              <input type="date" value={moveTo} onChange={(e) => setMoveTo(e.target.value)} />
            </Field>
            <div className="row wrap">
              <button
                type="button"
                className="btn"
                disabled={!isValidDate(moveTo)}
                onClick={() => {
                  void moveOccurrence(a.task!.template, a.task!.originalDate, moveTo);
                  onClose();
                }}
              >
                Move
              </button>
              <button
                type="button"
                className="btn ghost"
                onClick={() => {
                  void moveOccurrence(a.task!.template, a.task!.originalDate, addDays(date, 1), true);
                  onClose();
                }}
              >
                Snooze to tomorrow
              </button>
            </div>
          </>
        )}
      </div>
    </Sheet>
  );
}

function groupLabel(b: PlacedBlock, officeStart: number | null, officeEnd: number | null): string {
  if (b.category === 'sleep') return 'Night';
  if (officeStart !== null && officeEnd !== null) {
    if (b.start < officeStart) return 'Morning';
    if (b.start < officeEnd) return 'Office';
    if (b.start < 18 * 60) return 'Afternoon';
    return 'Evening';
  }
  if (b.start < 12 * 60) return 'Morning';
  if (b.start < 17 * 60) return 'Afternoon';
  return 'Evening';
}

export function Timeline({ plan, minute, isToday }: { plan: DayPlan; minute: number; isToday: boolean }) {
  const office = plan.solution.blocks.find((b) => b.category === 'office');
  const blocks = plan.solution.blocks.filter((b) => b.category !== 'sleep' || b.start > 12 * 60);
  const current = isToday ? blockAt(plan.solution.blocks, minute) : undefined;
  let lastGroup = '';
  const route = (b: PlacedBlock): string | null => {
    if (b.activity === 'workout' || b.activity === 'mobility') return '#/train';
    if (b.activity === 'lang-ar' && plan.lessons.ar) return `#/learn/lesson/${plan.lessons.ar.id}`;
    if (b.activity === 'lang-en' && plan.lessons.en) return `#/learn/lesson/${plan.lessons.en.id}`;
    if (b.activity === 'lang-secondary' && plan.secondaryTrack && plan.lessons[plan.secondaryTrack]) return `#/learn/lesson/${plan.lessons[plan.secondaryTrack]!.id}`;
    if (b.activity === 'channel' || b.activity === 'channel-check') return '#/plan/channels';
    if (b.activity === 'plan-tomorrow' || b.activity === 'review') return '#/today/review';
    if (b.category === 'meal') return '#/nutrition';
    if (b.taskId) return '#/plan/tasks';
    return null;
  };
  return (
    <div className="timeline" aria-label="Day timeline">
      {blocks.map((b) => {
        const g = groupLabel(b, office?.start ?? null, office?.end ?? null);
        const head = g !== lastGroup ? <div className="tl-group">{g}</div> : null;
        lastGroup = g;
        const href = route(b);
        const cls = `tl-block ${b.fixed ? 'fixed' : ''} ${current?.id === b.id ? 'now' : ''} ${isToday && b.end <= minute && b.end <= 1440 ? 'past' : ''}`;
        const inner = (
          <>
            <span className="tl-time">
              {formatHM(b.start)}
              <br />
              {formatHM(b.end)}
            </span>
            <span className="tl-title">
              <CatDot cat={b.category} /> {b.title}
              {b.shortened && <span className="badge warm" style={{ marginLeft: 6 }}>shortened</span>}
              {current?.id === b.id && <span className="sr-only"> (now)</span>}
            </span>
            <span className="faint" style={{ fontSize: '0.78rem' }}>
              {formatDuration(b.duration)}
            </span>
          </>
        );
        return (
          <div key={b.id}>
            {head}
            {href ? (
              <a className={cls} href={href} aria-current={current?.id === b.id ? 'time' : undefined}>
                {inner}
              </a>
            ) : (
              <div className={cls} aria-current={current?.id === b.id ? 'time' : undefined}>
                {inner}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

const SLOTS: { id: MealSlot; label: string }[] = [
  { id: 'morning', label: 'Morning' },
  { id: 'lunch', label: 'Lunch' },
  { id: 'snack', label: 'Snack' },
  { id: 'dinner', label: 'Dinner' },
];

export function TodayPage() {
  const s = useAppState();
  const route = useRoute();
  const { today, minute } = useToday();
  const qd = route.query.get('date');
  const date = qd && isValidDate(qd) ? qd : today;
  const isToday = date === today;
  const plan = useDayPlan(date);
  const occ = useOccurrenceMap();
  const [filter, setFilter] = useState<'all' | 'open' | 'done'>('all');
  const [mins, setMins] = useState<number | null>(null);
  const [menu, setMenu] = useState<DayAction | null>(null);
  const [edit, setEdit] = useState<DayAction | null>(null);
  const [showTimeline, setShowTimeline] = useState(false);

  const active = s.kv.activeSessionId ? s.col.sessions[s.kv.activeSessionId] : null;
  const pos = plan.position;
  const current = isToday ? blockAt(plan.solution.blocks, minute) : undefined;
  const next = isToday ? nextBlockAfter(plan.solution.blocks, minute) : undefined;

  const actions = plan.actions.filter((a) => (filter === 'all' ? true : filter === 'open' ? a.state === 'open' : a.state === 'done')).filter((a) => (mins ? a.state === 'open' && (a.durationMin ?? 0) > 0 && (a.durationMin ?? 0) <= mins : true));

  const cta = useMemo((): { label: string; href: string; sub?: string } | null => {
    if (!isToday) return null;
    if (active && active.status === 'in-progress') return { label: 'Resume session', href: '#/train/session', sub: active.title };
    const open = plan.actions.filter((a) => a.state === 'open' && a.planned);
    const workout = open.find((a) => a.kind === 'workout');
    const curAct = current?.activity;
    if (workout && (curAct === "workout" || curAct === "mobility")) return { label: `Start: ${workout.title}`, href: '#/train', sub: 'Readiness check first' };
    const lang = open.find((a) => a.kind.startsWith('lang') && (current?.activity?.startsWith('lang') ? a.time === current.start : true));
    if (lang && current?.activity?.startsWith('lang')) return { label: 'Start lesson', href: lang.route, sub: lang.title };
    // An unfinished workout stays the priority until the evening, even if its planned slot has passed.
    if (workout && minute < 20 * 60 + 30) {
      const late = workout.time !== null && workout.time + (workout.durationMin ?? 0) < minute;
      return { label: `Start: ${workout.title}`, href: "#/train", sub: late ? `Planned ${formatHM(workout.time!)} — doing it now is fine` : 'Readiness check first' };
    }
    const upcoming = open.filter((a) => a.time === null || a.time + (a.durationMin ?? 0) > minute).sort((a, b) => (a.time ?? 9999) - (b.time ?? 9999))[0];
    if (upcoming) {
      const verb = upcoming.kind === 'workout' ? 'Start training' : upcoming.kind.startsWith('lang') ? 'Start next lesson' : upcoming.kind === 'plan' ? 'Plan tomorrow' : 'Open next action';
      return { label: verb, href: upcoming.kind === 'workout' ? '#/train' : upcoming.route, sub: `${upcoming.title}${upcoming.time !== null ? ` · ${formatHM(upcoming.time)}` : ''}` };
    }
    if (open.length) return { label: 'Open remaining action', href: open[0].route, sub: open[0].title };
    if (minute >= 19 * 60) return { label: 'Evening review', href: '#/today/review', sub: 'Energy, one thing learned, tomorrow’s top 3' };
    return { label: 'Capture a task', href: '#/plan/tasks?new=1' };
  }, [isToday, active, plan.actions, current, minute]);

  // Carry forward (only with approval): yesterday's unfinished one-off tasks.
  const yesterday = addDays(today, -1);
  const carry = isToday ? carryForwardCandidates(Object.values(s.col.tasks), occ, yesterday) : [];

  const reviewsDue = dueCount(Object.values(s.col.reviews), date);
  const social = pos.kind === 'day' ? challengeForDay(pos.day) : null;
  const socialLog = s.col.social[date];
  const mealPlan = s.kv.mealPlan.days[weekday(date)];

  const toggleMeal = (slot: MealSlot) => {
    const id = `${date}:${slot}`;
    const prev: FoodLog | undefined = s.col.foodLogs[id];
    void store.put('foodLogs', { id, date, slot, done: !prev?.done, items: prev?.items ?? mealPlan?.[slot] ?? [], note: prev?.note ?? '', updatedAt: nowIso() });
  };

  const setMvd = (on: boolean) => {
    const base = s.kv.schedule.overrides[date]?.replace(MVD_SUFFIX, '') || s.kv.schedule.weekdayMap[weekday(date)];
    const overrides = { ...s.kv.schedule.overrides };
    if (on) overrides[date] = `${base}${MVD_SUFFIX}`;
    else if (base === s.kv.schedule.weekdayMap[weekday(date)]) delete overrides[date];
    else overrides[date] = base;
    void store.setKV('schedule', { ...s.kv.schedule, overrides });
  };

  return (
    <div className="stack">
      {/* Date header: eyebrow + large title, day arrows on the right */}
      <div className="row between" style={{ alignItems: 'flex-end' }}>
        <div className="grow">
          <span className="eyebrow">
            {pos.kind === 'day' ? `Day ${pos.day} of ${s.kv.programme.days} · Week ${pos.week}` : pos.kind === 'before' ? `${pos.daysUntil} day${pos.daysUntil === 1 ? '' : 's'} to Day 1` : pos.kind === 'final' ? 'Final review' : 'After the programme'}
          </span>
          <h1>{isToday ? 'Today' : formatHuman(date, { year: true })}</h1>
          <small className="muted">
            {pos.kind === 'day' ? pos.phase.name : ''}
            {!isToday && (date < today ? ' · past day' : ' · planned (not yet completed)')}
          </small>
        </div>
        <div className="row" style={{ gap: 6 }}>
          <button type="button" className="icon-btn bordered" aria-label="Previous day" onClick={() => navigate(`/today?date=${addDays(date, -1)}`)}>
            <Icon name="back" />
          </button>
          <button type="button" className="icon-btn bordered" aria-label="Next day" onClick={() => navigate(`/today?date=${addDays(date, 1)}`)}>
            <Icon name="next" />
          </button>
        </div>
      </div>
      {!isToday && (
        <a className="btn small" href="#/today" style={{ alignSelf: 'flex-start' }}>
          Back to today
        </a>
      )}

      {pos.kind === 'before' && isToday && (
        <div className="banner info">
          <span className="grow">
            Day 1 is {formatHuman(s.kv.programme.startDate, { year: true })}. You can preview and plan; nothing is marked complete in advance.
          </span>
          <a className="btn small" href={`#/today?date=${s.kv.programme.startDate}`}>
            Preview Day 1
          </a>
        </div>
      )}
      {(pos.kind === 'final' || pos.kind === 'after') && (
        <div className="card accent">
          <h2>{pos.kind === 'final' ? 'Final review day' : 'Programme complete'}</h2>
          <p className="muted">See what you actually logged, export your data and choose what to continue.</p>
          <a className="btn primary" href="#/progress/final">
            Open final review
          </a>
        </div>
      )}

      {/* Primary action */}
      {cta && (
        <a className="card accent" href={cta.href} style={{ textDecoration: 'none', color: 'inherit', display: 'block' }}>
          <div className="row between">
            <div className="grow">
              <small className="muted">Next up</small>
              <div style={{ fontSize: '1.15rem', fontWeight: 700 }}>{cta.label}</div>
              {cta.sub && <small className="muted">{cta.sub}</small>}
            </div>
            <span className="btn primary" aria-hidden>
              <Icon name="play" size={18} />
            </span>
          </div>
        </a>
      )}

      {/* Now / Next */}
      {isToday && (current || next) && (
        <div className="grid-2">
          <div className="card tight">
            <small className="muted">Now</small>
            <div style={{ fontWeight: 600 }}>{current ? current.title : 'Free time'}</div>
            {current && (
              <small className="faint">
                {formatHM(current.start)}–{formatHM(current.end)}
              </small>
            )}
          </div>
          <div className="card tight">
            <small className="muted">Next</small>
            <div style={{ fontWeight: 600 }}>{next ? next.title : '—'}</div>
            {next && (
              <small className="faint">
                {formatHM(next.start)} · {formatDuration(next.duration)}
              </small>
            )}
          </div>
        </div>
      )}

      {/* Capacity warnings */}
      {(plan.solution.overbooked || plan.solution.conflicts.length > 0) && (
        <div className="card warn" role="status">
          <h3>Not enough time for everything</h3>
          {plan.solution.conflicts.map((c) => (
            <p key={c.a + c.b} className="muted">
              {c.message}
            </p>
          ))}
          {plan.solution.unplaced.map((u) => (
            <p key={u.item.id}>
              <strong>{u.item.title}:</strong> <span className="muted">{u.reason}</span> <br />
              <small>Suggestion: {u.suggestion}</small>
            </p>
          ))}
          <small className="faint">Sleep, prayer and office blocks are never shortened automatically.</small>
        </div>
      )}
      {plan.secondaryNote && <div className="banner">{plan.secondaryNote}</div>}

      {/* Carry forward */}
      {carry.length > 0 && (
        <div className="card">
          <h3>Unfinished from yesterday</h3>
          <p className="muted">Bring these to today? Nothing moves without your approval.</p>
          {carry.map((c) => (
            <div key={c.key} className="row between" style={{ minHeight: 44 }}>
              <span>{c.title}</span>
              <button type="button" className="btn small" onClick={() => void moveOccurrence(c.template, c.originalDate, today)}>
                Move to today
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Commitments */}
      <SectionTitle
        title="Commitments"
        action={
          <span className="muted" style={{ fontSize: '0.85rem' }}>
            {plan.score.ratio === null ? plan.score.label : `${plan.score.completed}/${plan.score.eligible} done`}
            {plan.score.excused ? ` · ${plan.score.excused} skipped/rest` : ''}
          </span>
        }
      />
      <div className="card">
        {plan.score.ratio !== null && <Meter value={plan.score.ratio} label="Planned actions completed" />}
        <div className="row wrap" style={{ marginTop: 10 }}>
          <Segmented value={filter} onChange={setFilter} label="Filter" options={[{ value: 'all', label: 'All' }, { value: 'open', label: 'Outstanding' }, { value: 'done', label: 'Done' }]} />
        </div>
        <div className="chips" style={{ marginTop: 8 }} role="group" aria-label="What can I do in a few minutes?">
          <span className="muted" style={{ fontSize: '0.82rem', alignSelf: 'center' }}>
            I have:
          </span>
          {[5, 10, 20].map((m) => (
            <button key={m} type="button" className="chip" aria-pressed={mins === m} onClick={() => setMins(mins === m ? null : m)}>
              {m} min
            </button>
          ))}
        </div>
        <div className="list" style={{ marginTop: 6 }}>
          {actions.length === 0 && <p className="muted">{mins ? `Nothing open that fits in ${mins} minutes. A quick flashcard review always fits.` : filter === 'done' ? 'Nothing completed yet.' : 'Nothing here.'}</p>}
          {actions.map((a) => (
            <ActionRow key={a.id} a={a} date={date} onMore={setMenu} />
          ))}
        </div>
        {mins && mins <= 10 && reviewsDue > 0 && (
          <a className="btn small" href="#/learn/review">
            Review {Math.min(reviewsDue, 20)} flashcards
          </a>
        )}
        <div className="row wrap" style={{ marginTop: 8 }}>
          <a className="btn small ghost" href={`#/plan/tasks?new=1&date=${date}`}>
            <Icon name="plus" size={18} /> Add task
          </a>
          <label className="check" style={{ minHeight: 36 }}>
            <input type="checkbox" checked={plan.minimumViable} onChange={(e) => setMvd(e.target.checked)} />
            <span style={{ fontSize: '0.88rem' }}>Minimum viable day</span>
          </label>
        </div>
      </div>

      {/* Training */}
      <SectionTitle title="Training" action={<a href="#/train">Train</a>} />
      <div className="card">
        <div className="row between">
          <div>
            <h3>{plan.training.label}</h3>
            <small className="muted">
              {plan.training.kind === 'strength' ? `Level ${plan.training.level} · readiness check first · full, easy, short or recovery` : plan.training.kind === 'rest' ? 'Rest is a fully successful day. Optional gentle walk.' : '5–15 minutes, gentle'}
            </small>
          </div>
          {isToday && plan.training.kind !== 'rest' && (
            <a className="btn primary small" href={active ? '#/train/session' : '#/train'}>
              {active ? 'Resume' : 'Start'}
            </a>
          )}
        </div>
      </div>

      {/* Language */}
      <SectionTitle title="Language" action={<a href="#/learn">Learn</a>} />
      <div className="card stack-sm">
        {(['ar', 'en'] as const).map((t) =>
          plan.lessons[t] ? (
            <a key={t} className="row between" href={`#/learn/lesson/${plan.lessons[t]!.id}`} style={{ color: 'inherit', textDecoration: 'none', minHeight: 44 }}>
              <span>
                <strong>{trackMeta(t).name}</strong> · {plan.lessons[t]!.title}
                <br />
                <small className="muted">
                  Lesson {plan.lessons[t]!.order} · {plan.lessons[t]!.minutes} min
                </small>
              </span>
              <Icon name="next" />
            </a>
          ) : null,
        )}
        {plan.secondaryTrack && plan.lessons[plan.secondaryTrack] && (
          <a className="row between" href={`#/learn/lesson/${plan.lessons[plan.secondaryTrack]!.id}`} style={{ color: 'inherit', textDecoration: 'none', minHeight: 44 }}>
            <span>
              <strong>{trackMeta(plan.secondaryTrack).name}</strong> (rotation) · {plan.lessons[plan.secondaryTrack]!.title}
            </span>
            <Icon name="next" />
          </a>
        )}
        <a className="btn small" href="#/learn/review">
          {reviewsDue ? `${reviewsDue} review card${reviewsDue === 1 ? '' : 's'} due` : 'Flashcard review (none due)'}
        </a>
      </div>

      {/* Meals */}
      <SectionTitle title="Meals" action={<a href="#/nutrition">Nutrition</a>} />
      <div className="card">
        <div className="list">
          {SLOTS.map((slot) => {
            const log = s.col.foodLogs[`${date}:${slot.id}`];
            const items = mealPlan?.[slot.id] ?? [];
            return (
              <div key={slot.id} className={`list-item ${log?.done ? 'done' : ''}`}>
                <Tick checked={!!log?.done} onChange={() => toggleMeal(slot.id)} label={`${slot.label} eaten`} />
                <div className="main">
                  <div className="t">{slot.label}</div>
                  <div className="s">{items.map((i) => `${foodById(i.foodId)?.name ?? i.foodId}${i.servings !== 1 ? ` ×${i.servings}` : ''}`).join(', ') || 'Your usual meal'}</div>
                </div>
              </div>
            );
          })}
        </div>
        <small className="faint">Optional checklist — no weighing, no calorie targets. {s.kv.mealPlan.liverWeekday === weekday(date) ? 'Liver day: a small portion, cooked to 74 °C.' : ''}</small>
      </div>

      {/* Work & channels */}
      <SectionTitle title="Work & channels" action={<a href="#/plan/channels">Channels</a>} />
      <div className="card">
        <p className="muted" style={{ marginTop: 0 }}>
          Office hours are protected. {plan.actions.find((a) => a.kind === 'channel') ? 'One priority channel block is planned this evening.' : 'No channel block planned today.'}
        </p>
        <a className="btn small" href="#/plan/channels">
          Open channel board
        </a>
      </div>

      {/* Confidence (optional) */}
      {social && (
        <>
          <SectionTitle title="Optional confidence practice" />
          <div className="card">
            <h3>{social.title}</h3>
            <p className="muted">{social.how}</p>
            <div className="row wrap">
              <button
                type="button"
                className={`btn small ${socialLog?.done ? 'primary' : ''}`}
                onClick={() => void store.put('social', { id: date, date, challengeId: social.id, done: !socialLog?.done, comfort: socialLog?.comfort ?? null, note: socialLog?.note ?? '', updatedAt: nowIso() })}
              >
                {socialLog?.done ? 'Practised ✓' : 'I practised this'}
              </button>
              <small className="faint">Optional. Not part of the score.</small>
            </div>
          </div>
        </>
      )}

      {/* Evening review */}
      <SectionTitle title="Evening review" />
      <a className="card" href="#/today/review" style={{ textDecoration: 'none', color: 'inherit', display: 'block' }}>
        <div className="row between">
          <span>{s.col.dailyReviews[date] ? 'Review saved — edit' : 'Energy, one thing learned, one improvement, tomorrow’s top 3'}</span>
          <Icon name="next" />
        </div>
      </a>

      {/* Timeline */}
      <SectionTitle
        title="Timeline"
        action={
          <button type="button" className="btn ghost small" onClick={() => setShowTimeline(!showTimeline)} aria-expanded={showTimeline}>
            {showTimeline ? 'Hide' : 'Show'}
          </button>
        }
      />
      <div className="row wrap muted" style={{ fontSize: '0.85rem' }}>
        <span>{plan.template.name}</span>·<span>Free time {formatDuration(plan.solution.freeMinutes)}</span>·<span>Planned flexible work {formatDuration(plan.solution.flexibleLoad)}</span>
        <a href="#/plan/schedule">Edit schedule</a>
      </div>
      {showTimeline && <Timeline plan={plan} minute={minute} isToday={isToday} />}

      {menu && <ActionMenu a={menu} date={date} onClose={() => setMenu(null)} onEdit={() => { setEdit(menu); setMenu(null); }} />}
      {edit?.task && <TaskEditor task={edit.task.template} occurrenceDate={edit.task.originalDate} onClose={() => setEdit(null)} />}
    </div>
  );
}
