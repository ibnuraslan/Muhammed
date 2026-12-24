import { useState } from 'react';
import { newTask, saveTask } from '../app/actions';
import { addDays, formatHM, parseHM, todayIn, weekday, WEEKDAY_SHORT, type CivilDate } from '../domain/date';
import { splitSeries, validateTask, type Recurrence, type TaskCategory, type TaskTemplate } from '../domain/tasks';
import { nowIso, store, uid, useAppState } from '../storage/store';
import { toast } from './Toast';
import { Field, Sheet } from './ui';

const CATS: TaskCategory[] = ['personal', 'work', 'channel', 'training', 'language', 'nutrition', 'grooming', 'health', 'errand', 'other'];

type RecType = Recurrence['type'] | 'inbox';

/**
 * Create or edit a task. Only the title is required. When editing a recurring
 * task from a specific date, the user chooses "only this occurrence" or
 * "this and future occurrences".
 */
export function TaskEditor({ task, onClose, occurrenceDate, defaults }: { task?: TaskTemplate; onClose: () => void; occurrenceDate?: CivilDate; defaults?: Partial<TaskTemplate> }) {
  const s = useAppState();
  const today = todayIn(s.kv.programme.timezone);
  const base = task ?? newTask({ title: '', ...defaults });
  const [title, setTitle] = useState(base.title);
  const [notes, setNotes] = useState(base.notes);
  const [category, setCategory] = useState<TaskCategory>(base.category);
  const [priority, setPriority] = useState(base.priority);
  const [duration, setDuration] = useState(base.durationMin ? String(base.durationMin) : '');
  const [time, setTime] = useState(base.time !== null ? formatHM(base.time) : '');
  const [deadline, setDeadline] = useState(base.deadline ?? '');
  const [tags, setTags] = useState(base.tags.join(', '));
  const [channelId, setChannelId] = useState(base.channelId ?? '');
  const r = base.recurrence;
  const [recType, setRecType] = useState<RecType>(r.type === 'once' && r.date === null ? 'inbox' : r.type);
  const [date, setDate] = useState(r.type === 'once' ? r.date ?? today : r.start);
  const [days, setDays] = useState<number[]>(r.type === 'weekdays' ? r.days : [0, 1, 2, 3, 4]);
  const [until, setUntil] = useState(r.type !== 'once' ? r.until ?? '' : '');
  const [subtasks, setSubtasks] = useState(base.subtasks);
  const [newSub, setNewSub] = useState('');
  const [scope, setScope] = useState<'one' | 'future' | 'all'>('all');
  const [errors, setErrors] = useState<string[]>([]);
  const recurring = task && task.recurrence.type !== 'once';

  const build = (): TaskTemplate => {
    const rec: Recurrence =
      recType === 'inbox'
        ? { type: 'once', date: null }
        : recType === 'once'
          ? { type: 'once', date }
          : recType === 'daily'
            ? { type: 'daily', start: date, until: until || null }
            : recType === 'weekdays'
              ? { type: 'weekdays', days: [...days].sort(), start: date, until: until || null }
              : { type: 'weekly', weekday: weekday(date), start: date, until: until || null };
    return {
      ...base,
      title: title.trim(),
      notes,
      category,
      priority,
      durationMin: duration ? Math.round(Number(duration)) : null,
      time: time ? parseHM(time) : null,
      deadline: deadline || null,
      tags: tags.split(',').map((t) => t.trim()).filter(Boolean),
      channelId: channelId || null,
      recurrence: rec,
      subtasks,
    };
  };

  const save = async () => {
    const t = build();
    const errs = validateTask(t);
    if (time && parseHM(time) === null) errs.push('Time must be HH:MM.');
    setErrors(errs);
    if (errs.length) return;
    if (task && recurring && occurrenceDate && scope === 'one') {
      // One-occurrence override: title/time/duration only; the series is unchanged.
      const key = `${task.id}@${occurrenceDate}`;
      const prev = s.col.occurrences[key];
      await store.put('occurrences', {
        ...(prev ?? { status: 'open' as const, completedAt: null, planned: true }),
        id: key,
        templateId: task.id,
        date: occurrenceDate,
        title: t.title,
        time: t.time,
        durationMin: t.durationMin,
        updatedAt: nowIso(),
      });
      toast('Updated this occurrence only');
    } else if (task && recurring && occurrenceDate && scope === 'future' && occurrenceDate > (task.recurrence as { start: string }).start) {
      const [ended, next] = splitSeries(task, occurrenceDate, { ...t, recurrence: t.recurrence }, uid('task'), nowIso());
      await store.putMany('tasks', [ended, next]);
      toast('Updated this and future occurrences');
    } else {
      await saveTask(t);
      toast(task ? 'Task saved' : 'Task added');
    }
    onClose();
  };

  return (
    <Sheet title={task ? 'Edit task' : 'New task'} onClose={onClose}>
      <form
        className="stack"
        onSubmit={(e) => {
          e.preventDefault();
          void save();
        }}
      >
        {errors.length > 0 && (
          <div className="banner danger" role="alert">
            {errors.join(' ')}
          </div>
        )}
        <Field label="Title (required)">
          <input type="text" value={title} onChange={(e) => setTitle(e.target.value)} maxLength={200} aria-invalid={errors.includes('Title is required.')} autoFocus />
        </Field>
        {recurring && occurrenceDate && (
          <fieldset className="card tight">
            <legend className="muted">Apply changes to</legend>
            {(['one', 'future', 'all'] as const).map((v) => (
              <label key={v} className="check">
                <input type="radio" name="scope" checked={scope === v} onChange={() => setScope(v)} />
                {v === 'one' ? `Only ${occurrenceDate} (title, time, duration)` : v === 'future' ? `This and future occurrences (from ${occurrenceDate})` : 'Entire series'}
              </label>
            ))}
          </fieldset>
        )}
        <div className="grid-2">
          <Field label="When">
            <select value={recType} onChange={(e) => setRecType(e.target.value as RecType)} disabled={recurring && scope === 'one'}>
              <option value="inbox">Inbox (no date)</option>
              <option value="once">One date</option>
              <option value="daily">Every day</option>
              <option value="weekdays">Selected weekdays</option>
              <option value="weekly">Weekly</option>
            </select>
          </Field>
          {recType !== 'inbox' && (
            <Field label={recType === 'once' ? 'Date' : 'Starts'}>
              <input type="date" value={date} onChange={(e) => setDate(e.target.value)} />
            </Field>
          )}
        </div>
        {recType === 'weekdays' && (
          <div className="chips" role="group" aria-label="Weekdays">
            {WEEKDAY_SHORT.map((d, i) => (
              <button key={d} type="button" className="chip" aria-pressed={days.includes(i)} onClick={() => setDays(days.includes(i) ? days.filter((x) => x !== i) : [...days, i])}>
                {d}
              </button>
            ))}
          </div>
        )}
        {recType !== 'once' && recType !== 'inbox' && (
          <Field label="Ends (optional)">
            <input type="date" value={until} min={date} onChange={(e) => setUntil(e.target.value)} />
          </Field>
        )}
        <div className="grid-2">
          <Field label="Time (optional)" hint="Fixed time; leave empty for flexible">
            <input type="time" value={time} onChange={(e) => setTime(e.target.value)} />
          </Field>
          <Field label="Duration, minutes" hint="Counts in the day's time budget">
            <input type="number" inputMode="numeric" min={1} max={600} value={duration} onChange={(e) => setDuration(e.target.value)} />
          </Field>
        </div>
        <div className="grid-2">
          <Field label="Category">
            <select value={category} onChange={(e) => setCategory(e.target.value as TaskCategory)}>
              {CATS.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Priority">
            <select value={priority} onChange={(e) => setPriority(Number(e.target.value) as 1 | 2 | 3 | 4)}>
              <option value={1}>1 · Highest</option>
              <option value={2}>2 · High</option>
              <option value={3}>3 · Normal</option>
              <option value={4}>4 · Low</option>
            </select>
          </Field>
        </div>
        <details>
          <summary className="muted" style={{ minHeight: 44, display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
            More: notes, deadline, tags, checklist, channel
          </summary>
          <div className="stack" style={{ marginTop: 8 }}>
            <Field label="Notes">
              <textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
            </Field>
            <div className="grid-2">
              <Field label="Deadline">
                <input type="date" value={deadline} onChange={(e) => setDeadline(e.target.value)} />
              </Field>
              <Field label="Channel">
                <select value={channelId} onChange={(e) => setChannelId(e.target.value)}>
                  <option value="">None</option>
                  {Object.values(s.col.channels).filter((c) => !c.archived).map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </Field>
            </div>
            <Field label="Tags (comma separated)">
              <input type="text" value={tags} onChange={(e) => setTags(e.target.value)} />
            </Field>
            <div className="stack-sm">
              <span className="muted">Checklist</span>
              {subtasks.map((st) => (
                <div key={st.id} className="row">
                  <input type="checkbox" aria-label={`Done: ${st.title}`} checked={st.done} onChange={() => setSubtasks(subtasks.map((x) => (x.id === st.id ? { ...x, done: !x.done } : x)))} style={{ width: 22, height: 22 }} />
                  <span className="grow">{st.title}</span>
                  <button type="button" className="btn ghost small" onClick={() => setSubtasks(subtasks.filter((x) => x.id !== st.id))}>
                    Remove
                  </button>
                </div>
              ))}
              <div className="row">
                <input type="text" placeholder="Add checklist item" value={newSub} onChange={(e) => setNewSub(e.target.value)} />
                <button
                  type="button"
                  className="btn small"
                  onClick={() => {
                    if (newSub.trim()) setSubtasks([...subtasks, { id: uid('st'), title: newSub.trim(), done: false }]);
                    setNewSub('');
                  }}
                >
                  Add
                </button>
              </div>
            </div>
          </div>
        </details>
        <div className="row" style={{ justifyContent: 'flex-end' }}>
          {!task && recType === 'once' && date === today && (
            <button type="button" className="btn ghost small" onClick={() => setDate(addDays(today, 1))}>
              Tomorrow
            </button>
          )}
          <button type="button" className="btn ghost" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn primary">
            Save
          </button>
        </div>
      </form>
    </Sheet>
  );
}
