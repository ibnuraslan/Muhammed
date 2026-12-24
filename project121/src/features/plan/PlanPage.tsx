import { useState } from 'react';
import { useDayPlan, useToday } from '../../app/hooks';
import { Field, Icon, SectionTitle } from '../../components/ui';
import { formatDuration, formatHuman, isValidDate, weekday } from '../../domain/date';
import { store, useAppState } from '../../storage/store';
import { Timeline } from '../today/TodayPage';

export default function PlanPage() {
  const s = useAppState();
  const { today, minute } = useToday();
  const [date, setDate] = useState(today);
  const plan = useDayPlan(date);
  const sched = s.kv.schedule;
  const tasks = Object.values(s.col.tasks).filter((t) => !t.deletedAt && !t.archived);
  const inbox = tasks.filter((t) => t.recurrence.type === 'once' && t.recurrence.date === null);
  const activeItems = Object.values(s.col.content).filter((c) => !c.deletedAt && c.stage !== 'Published');

  const setTemplate = (id: string) => {
    const overrides = { ...sched.overrides };
    if (!id || id === sched.weekdayMap[weekday(date)]) delete overrides[date];
    else overrides[date] = id;
    void store.setKV('schedule', { ...sched, overrides });
  };

  return (
    <div className="stack">
      <h1>Plan</h1>
      <div className="grid-auto">
        <a className="tile" href="#/plan/tasks">
          <span className="k">Tasks</span>
          <span className="v">{tasks.length} active</span>
          <span className="k">{inbox.length} in inbox</span>
        </a>
        <a className="tile" href="#/plan/week">
          <span className="k">Week preview</span>
          <span className="v">Time budget</span>
          <span className="k">Conflicts & load</span>
        </a>
        <a className="tile" href="#/plan/channels">
          <span className="k">Channels</span>
          <span className="v">{activeItems.length} in progress</span>
          <span className="k">Workflow board</span>
        </a>
        <a className="tile" href="#/plan/schedule">
          <span className="k">Schedule</span>
          <span className="v">Templates</span>
          <span className="k">Anchors & blocks</span>
        </a>
        <a className="tile" href="#/nutrition">
          <span className="k">Nutrition</span>
          <span className="v">Meals & groceries</span>
          <span className="k">SAR budget</span>
        </a>
      </div>

      <SectionTitle title="Day plan" />
      <div className="card stack-sm">
        <div className="grid-2">
          <Field label="Date">
            <input type="date" value={date} onChange={(e) => isValidDate(e.target.value) && setDate(e.target.value)} />
          </Field>
          <Field label="Day template">
            <select value={sched.overrides[date]?.replace('#mvd', '') ?? sched.weekdayMap[weekday(date)]} onChange={(e) => setTemplate(e.target.value)}>
              {sched.templates.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name}
                  {t.id === sched.weekdayMap[weekday(date)] ? ' (default)' : ''}
                </option>
              ))}
            </select>
          </Field>
        </div>
        <small className="muted">
          {formatHuman(date, { year: true })} · free {formatDuration(plan.solution.freeMinutes)} · flexible work {formatDuration(plan.solution.flexibleLoad)}
          {plan.solution.overbooked ? ' · over capacity' : ''}
        </small>
        <small className="faint">{plan.template.description}</small>
      </div>
      {plan.solution.unplaced.length > 0 && (
        <div className="card warn">
          <h3>Doesn’t fit</h3>
          {plan.solution.unplaced.map((u) => (
            <p key={u.item.id}>
              <strong>{u.item.title}</strong> — {u.reason}
              <br />
              <small>{u.suggestion}</small>
            </p>
          ))}
        </div>
      )}
      <Timeline plan={plan} minute={minute} isToday={date === today} />
      <a className="btn" href={`#/today?date=${date}`}>
        Open this day’s checklist <Icon name="next" size={16} />
      </a>
    </div>
  );
}
