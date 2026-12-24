import { useEffect, useMemo, useState } from 'react';
import { patchOcc, purgeTask, restoreTask, saveTask, softDeleteTask } from '../../app/actions';
import { useOccurrenceMap, useToday } from '../../app/hooks';
import { useRoute } from '../../app/router';
import { TaskEditor } from '../../components/TaskEditor';
import { toast } from '../../components/Toast';
import { BackLink, CatDot, Confirm, Icon, Segmented, Tick, downloadFile } from '../../components/ui';
import { addDays, addMonths, dateRange, formatHM, formatHuman, isValidDate, monthDates, WEEKDAY_SHORT, weekday } from '../../domain/date';
import { buildIcs, type IcsEvent } from '../../domain/ics';
import { occurrenceKey, tasksForDate, type DayTask, type TaskTemplate } from '../../domain/tasks';
import { nowIso, store, useAppState } from '../../storage/store';

type View = 'today' | 'inbox' | 'upcoming' | 'all' | 'calendar' | 'completed' | 'deleted';

function recurrenceText(t: TaskTemplate): string {
  const r = t.recurrence;
  if (r.type === 'once') return r.date ? formatHuman(r.date) : 'Inbox';
  if (r.type === 'daily') return `Daily from ${formatHuman(r.start)}${r.until ? ` to ${formatHuman(r.until)}` : ''}`;
  if (r.type === 'weekly') return `Weekly on ${WEEKDAY_SHORT[r.weekday]}`;
  return `${r.days.map((d) => WEEKDAY_SHORT[d]).join(', ')}`;
}

export default function TasksPage() {
  const s = useAppState();
  const route = useRoute();
  const { today } = useToday();
  const occ = useOccurrenceMap();
  const [view, setView] = useState<View>('today');
  const [q, setQ] = useState('');
  const [sort, setSort] = useState<'manual' | 'priority' | 'date'>('manual');
  const [hideDone, setHideDone] = useState(true);
  const [editing, setEditing] = useState<{ task?: TaskTemplate; date?: string; defaults?: Partial<TaskTemplate> } | null>(null);
  const [selected, setSelected] = useState<string[]>([]);
  const [purge, setPurge] = useState<TaskTemplate | null>(null);
  const [calMonth, setCalMonth] = useState(today.slice(0, 7));
  const [calDay, setCalDay] = useState(today);

  useEffect(() => {
    if (route.query.get('new')) {
      const d = route.query.get('date');
      setEditing({ defaults: d && isValidDate(d) ? { recurrence: { type: 'once', date: d } } : undefined });
    }
    const tid = route.query.get('task');
    if (tid && s.col.tasks[tid]) setEditing({ task: s.col.tasks[tid] });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [route.query.toString()]);

  const all = Object.values(s.col.tasks);
  const live = all.filter((t) => !t.deletedAt && !t.archived);
  const matchQ = (t: { title: string; notes?: string; tags?: string[] }) => !q || `${t.title} ${t.notes ?? ''} ${(t.tags ?? []).join(' ')}`.toLowerCase().includes(q.toLowerCase());

  const sortTasks = <T extends { template: TaskTemplate } | TaskTemplate>(list: T[]): T[] => {
    const tpl = (x: T) => ('template' in x ? x.template : x) as TaskTemplate;
    return [...list].sort((a, b) =>
      sort === 'priority' ? tpl(a).priority - tpl(b).priority : sort === 'date' ? (tpl(a).deadline ?? '9999').localeCompare(tpl(b).deadline ?? '9999') : tpl(a).order - tpl(b).order,
    );
  };

  const dayList = (date: string): DayTask[] => sortTasks(tasksForDate(live, occ, date).filter((d) => matchQ(d.template) && (!hideDone || d.status !== 'done')));

  const upcoming = useMemo(() => dateRange(addDays(today, 1), addDays(today, 14)).map((d) => ({ d, items: tasksForDate(live, occ, d).filter((x) => matchQ(x.template)) })).filter((x) => x.items.length), [live, occ, today, q]); // eslint-disable-line react-hooks/exhaustive-deps

  const completed = Object.values(s.col.occurrences)
    .filter((o) => o.completedAt && !o.templateId.startsWith('sys:'))
    .sort((a, b) => (b.completedAt ?? '').localeCompare(a.completedAt ?? ''))
    .slice(0, 100);

  const toggle = async (d: DayTask) => {
    const key = d.key;
    if (d.status === 'done') await patchOcc(key, { status: 'open', completedAt: null });
    else await patchOcc(key, { status: 'done', completedAt: nowIso() });
  };

  const inboxDone = (t: TaskTemplate) => s.col.occurrences[occurrenceKey(t.id, 'inbox')]?.completedAt;

  const reorder = async (t: TaskTemplate, dir: -1 | 1) => {
    const list = sortTasks(live);
    const i = list.findIndex((x) => x.id === t.id);
    const j = i + dir;
    if (j < 0 || j >= list.length) return;
    const a = list[i], b = list[j];
    await store.putMany('tasks', [
      { ...a, order: b.order === a.order ? a.order + dir : b.order, updatedAt: nowIso() },
      { ...b, order: a.order, updatedAt: nowIso() },
    ]);
  };

  const exportIcs = () => {
    const events: IcsEvent[] = [];
    for (const d of dateRange(today, addDays(today, 30))) {
      for (const t of tasksForDate(live, occ, d)) {
        events.push({ uid: `${t.key}`, title: t.title, date: d, start: t.time, durationMin: t.durationMin ?? 30, description: t.template.notes || undefined });
      }
    }
    if (!events.length) return toast('No dated tasks in the next 30 days.');
    downloadFile('project121-tasks.ics', buildIcs(events, s.kv.programme.timezone, nowIso()), 'text/calendar');
    toast(`Exported ${events.length} events. Import the file into your own calendar app.`);
  };

  const bulk = async (action: 'done' | 'delete') => {
    for (const key of selected) {
      if (action === 'done') await patchOcc(key, { status: 'done', completedAt: nowIso() });
      else {
        const t = s.col.tasks[key.split('@')[0]];
        if (t) await store.put('tasks', { ...t, deletedAt: nowIso(), updatedAt: nowIso() });
      }
    }
    toast(action === 'done' ? `${selected.length} marked done` : `${selected.length} deleted (restore from Deleted)`);
    setSelected([]);
  };

  const Row = ({ d, date }: { d: DayTask; date: string }) => (
    <div className={`list-item ${d.status === 'done' ? 'done' : ''}`}>
      <input type="checkbox" aria-label={`Select ${d.title}`} checked={selected.includes(d.key)} onChange={() => setSelected(selected.includes(d.key) ? selected.filter((x) => x !== d.key) : [...selected, d.key])} style={{ width: 20, height: 20 }} />
      <Tick checked={d.status === 'done'} label={`Done: ${d.title}`} onChange={() => void toggle(d)} />
      <button type="button" className="main btn ghost" style={{ justifyContent: 'flex-start', textAlign: 'left', padding: 0, height: 'auto', whiteSpace: 'normal' }} onClick={() => setEditing({ task: d.template, date })}>
        <span>
          <span className="t">{d.title}</span>
          <br />
          <span className="s row wrap" style={{ gap: 6 }}>
            <CatDot cat={d.template.category} />
            {d.time !== null && formatHM(d.time)}
            {d.durationMin ? ` · ${d.durationMin} min` : ''}
            {` · P${d.template.priority}`}
            {d.template.recurrence.type !== 'once' && ' · repeats'}
            {d.template.deadline && ` · due ${formatHuman(d.template.deadline)}`}
            {d.template.subtasks.length > 0 && ` · ${d.template.subtasks.filter((x) => x.done).length}/${d.template.subtasks.length}`}
            {d.status === 'skipped' && ' · skipped'}
          </span>
        </span>
      </button>
      {sort === 'manual' && (
        <span className="row" style={{ gap: 0 }}>
          <button type="button" className="icon-btn" aria-label={`Move ${d.title} up`} onClick={() => void reorder(d.template, -1)}>
            <Icon name="up" size={18} />
          </button>
          <button type="button" className="icon-btn" aria-label={`Move ${d.title} down`} onClick={() => void reorder(d.template, 1)}>
            <Icon name="down" size={18} />
          </button>
        </span>
      )}
    </div>
  );

  // Calendar
  const monthStart = `${calMonth}-01`;
  const lead = weekday(monthStart);
  const monthDays = monthDates(calMonth);

  return (
    <div className="stack">
      <BackLink href="#/plan" label="Plan" />
      <div className="row between">
        <h1>Tasks</h1>
        <button type="button" className="btn primary small" onClick={() => setEditing({})}>
          <Icon name="plus" size={18} /> New
        </button>
      </div>
      <div className="row wrap" style={{ overflowX: 'auto' }}>
        <Segmented
          value={view}
          onChange={setView}
          label="Task view"
          options={[
            { value: 'today', label: 'Today' },
            { value: 'inbox', label: 'Inbox' },
            { value: 'upcoming', label: 'Upcoming' },
            { value: 'all', label: 'All' },
            { value: 'calendar', label: 'Calendar' },
            { value: 'completed', label: 'Completed' },
            { value: 'deleted', label: 'Deleted' },
          ]}
        />
      </div>
      <div className="row wrap">
        <input type="search" placeholder="Search tasks" aria-label="Search tasks" value={q} onChange={(e) => setQ(e.target.value)} style={{ flex: '1 1 180px' }} />
        <select aria-label="Sort" value={sort} onChange={(e) => setSort(e.target.value as typeof sort)} style={{ width: 140 }}>
          <option value="manual">Manual order</option>
          <option value="priority">Priority</option>
          <option value="date">Deadline</option>
        </select>
        <label className="check" style={{ minHeight: 36 }}>
          <input type="checkbox" checked={hideDone} onChange={(e) => setHideDone(e.target.checked)} />
          Hide completed
        </label>
      </div>
      {selected.length > 0 && (
        <div className="card tight row wrap">
          <span className="grow">{selected.length} selected</span>
          <button type="button" className="btn small" onClick={() => void bulk('done')}>
            Mark done
          </button>
          <button type="button" className="btn small danger" onClick={() => void bulk('delete')}>
            Delete
          </button>
          <button type="button" className="btn small ghost" onClick={() => setSelected([])}>
            Clear
          </button>
        </div>
      )}

      {view === 'today' && (
        <div className="card list">
          {dayList(today).length === 0 && <p className="muted">No tasks for today.</p>}
          {dayList(today).map((d) => (
            <Row key={d.key} d={d} date={today} />
          ))}
        </div>
      )}

      {view === 'inbox' && (
        <div className="card list">
          {live.filter((t) => t.recurrence.type === 'once' && t.recurrence.date === null && matchQ(t) && (!hideDone || !inboxDone(t))).length === 0 && <p className="muted">Inbox is empty. Quick-add (+) a task with no date to capture it here.</p>}
          {sortTasks(live.filter((t) => t.recurrence.type === 'once' && t.recurrence.date === null && matchQ(t) && (!hideDone || !inboxDone(t)))).map((t) => (
            <div key={t.id} className={`list-item ${inboxDone(t) ? 'done' : ''}`}>
              <Tick checked={!!inboxDone(t)} label={`Done: ${t.title}`} onChange={() => void patchOcc(occurrenceKey(t.id, 'inbox'), inboxDone(t) ? { status: 'open', completedAt: null } : { status: 'done', completedAt: nowIso() })} />
              <button type="button" className="main btn ghost" style={{ justifyContent: 'flex-start', padding: 0, whiteSpace: 'normal', textAlign: 'left' }} onClick={() => setEditing({ task: t })}>
                <span className="t">{t.title}</span>
              </button>
              <button type="button" className="btn small" onClick={() => void saveTask({ ...t, recurrence: { type: 'once', date: today } })}>
                Today
              </button>
            </div>
          ))}
        </div>
      )}

      {view === 'upcoming' && (
        <div className="stack-sm">
          {upcoming.length === 0 && <p className="muted">Nothing in the next 14 days.</p>}
          {upcoming.map(({ d, items }) => (
            <div key={d} className="card">
              <strong>{formatHuman(d)}</strong>
              <div className="list">
                {sortTasks(items).map((x) => (
                  <Row key={x.key} d={x} date={d} />
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {view === 'all' && (
        <div className="card list">
          {sortTasks(live.filter(matchQ)).map((t) => (
            <div key={t.id} className="list-item">
              <CatDot cat={t.category} />
              <button type="button" className="main btn ghost" style={{ justifyContent: 'flex-start', padding: 0, whiteSpace: 'normal', textAlign: 'left', height: 'auto' }} onClick={() => setEditing({ task: t })}>
                <span>
                  <span className="t">{t.title}</span>
                  <br />
                  <span className="s">
                    {recurrenceText(t)} · P{t.priority}
                    {t.tags.length ? ` · ${t.tags.join(', ')}` : ''}
                  </span>
                </span>
              </button>
              <button type="button" className="btn ghost small" onClick={() => void saveTask({ ...t, archived: true })}>
                Archive
              </button>
              <button type="button" className="icon-btn" aria-label={`Delete ${t.title}`} onClick={() => void softDeleteTask(t)}>
                <Icon name="trash" size={18} />
              </button>
            </div>
          ))}
          {all.filter((t) => t.archived && !t.deletedAt).length > 0 && (
            <details>
              <summary className="muted" style={{ minHeight: 44, display: 'flex', alignItems: 'center' }}>
                Archived ({all.filter((t) => t.archived && !t.deletedAt).length})
              </summary>
              {all.filter((t) => t.archived && !t.deletedAt).map((t) => (
                <div key={t.id} className="list-item">
                  <span className="main">{t.title}</span>
                  <button type="button" className="btn small" onClick={() => void restoreTask(t)}>
                    Unarchive
                  </button>
                </div>
              ))}
            </details>
          )}
        </div>
      )}

      {view === 'calendar' && (
        <div className="card stack-sm">
          <div className="row between">
            <button type="button" className="btn small" onClick={() => setCalMonth(addMonths(calMonth, -1))}>
              ←
            </button>
            <strong>{formatHuman(monthStart, { weekday: false, year: true }).replace(/^1 /, '')}</strong>
            <button type="button" className="btn small" onClick={() => setCalMonth(addMonths(calMonth, 1))}>
              →
            </button>
          </div>
          <div className="cal">
            {WEEKDAY_SHORT.map((d) => (
              <span key={d} className="dow">
                {d}
              </span>
            ))}
            {Array.from({ length: lead }, (_, i) => (
              <span key={`l${i}`} className="cal-day out" />
            ))}
            {monthDays.map((d) => {
              const n = tasksForDate(live, occ, d).length;
              return (
                <button key={d} type="button" className={`cal-day ${d === today ? 'today' : ''} ${d === calDay ? 'selected' : ''} ${d > today ? 'future' : ''}`} onClick={() => setCalDay(d)} aria-label={`${formatHuman(d)}: ${n} tasks`}>
                  {Number(d.slice(8))}
                  <span className="mark">{n ? `${n}` : ''}</span>
                </button>
              );
            })}
          </div>
          <strong>{formatHuman(calDay, { year: true })}</strong>
          <div className="list">
            {dayList(calDay).length === 0 && <p className="muted">No tasks.</p>}
            {dayList(calDay).map((d) => (
              <Row key={d.key} d={d} date={calDay} />
            ))}
          </div>
          <button type="button" className="btn small" onClick={() => setEditing({ defaults: { recurrence: { type: 'once', date: calDay } } })}>
            Add task on this day
          </button>
        </div>
      )}

      {view === 'completed' && (
        <div className="card list">
          {completed.length === 0 && <p className="muted">No completed tasks yet.</p>}
          {completed.map((o) => (
            <div key={o.id} className="list-item done">
              <span className="main">
                <span className="t">{o.title ?? s.col.tasks[o.templateId]?.title ?? 'Task'}</span>
                <br />
                <span className="s">{o.date === 'inbox' ? 'Inbox' : formatHuman(o.date)} · completed {o.completedAt?.slice(0, 10)}</span>
              </span>
              <button type="button" className="btn ghost small" onClick={() => void patchOcc(o.id, { status: 'open', completedAt: null })}>
                Undo
              </button>
            </div>
          ))}
        </div>
      )}

      {view === 'deleted' && (
        <div className="card list">
          {all.filter((t) => t.deletedAt).length === 0 && <p className="muted">Nothing deleted.</p>}
          {all.filter((t) => t.deletedAt).map((t) => (
            <div key={t.id} className="list-item">
              <span className="main t">{t.title}</span>
              <button type="button" className="btn small" onClick={() => void restoreTask(t)}>
                Restore
              </button>
              <button type="button" className="btn small danger" onClick={() => setPurge(t)}>
                Delete forever
              </button>
            </div>
          ))}
        </div>
      )}

      <div className="card stack-sm">
        <strong>Reminders & calendar</strong>
        <small className="muted">
          This is a static offline app with no push server, so background alarms are not reliable. Export upcoming tasks to your own calendar app (.ics) for alerts — no Google/Facebook login is ever requested.
        </small>
        <button type="button" className="btn small" onClick={exportIcs}>
          Export next 30 days (.ics)
        </button>
      </div>

      {editing && <TaskEditor task={editing.task} occurrenceDate={editing.date} defaults={editing.defaults} onClose={() => setEditing(null)} />}
      {purge && (
        <Confirm
          title="Delete forever?"
          danger
          body={<p>“{purge.title}” and its completion history will be removed permanently.</p>}
          confirmLabel="Delete forever"
          onCancel={() => setPurge(null)}
          onConfirm={() => {
            void purgeTask(purge);
            setPurge(null);
          }}
        />
      )}
    </div>
  );
}
