import { useState } from 'react';
import { useToday } from '../../app/hooks';
import { useRoute } from '../../app/router';
import { toast } from '../../components/Toast';
import { BackLink, Field, Segmented } from '../../components/ui';
import { addDays, formatHM, formatHuman, isValidDate, parseHM } from '../../domain/date';
import { newTask, saveTask } from '../../app/actions';
import { nowIso, store, useAppState } from '../../storage/store';

/** Optional evening review: nothing here is required. */
export default function EveningReview() {
  const s = useAppState();
  const { today } = useToday();
  const route = useRoute();
  const qd = route.query.get('date');
  const date = qd && isValidDate(qd) ? qd : today;
  const prev = s.col.dailyReviews[date];
  const sleepId = addDays(date, 1);
  const prevSleep = s.col.sleep[sleepId];
  const [energy, setEnergy] = useState<string>(prev?.energy ? String(prev.energy) : '');
  const [learned, setLearned] = useState(prev?.learned ?? '');
  const [improve, setImprove] = useState(prev?.improve ?? '');
  const [top3, setTop3] = useState<string[]>(prev?.top3 ?? ['', '', '']);
  const [notes, setNotes] = useState(prev?.notes ?? '');
  const [bed, setBed] = useState(prevSleep?.bedtime !== null && prevSleep?.bedtime !== undefined ? formatHM(prevSleep.bedtime) : '');
  const [addTasks, setAddTasks] = useState(true);

  const lastNight = s.col.sleep[date];
  const [wake, setWake] = useState(lastNight?.wake !== null && lastNight?.wake !== undefined ? formatHM(lastNight.wake) : '');
  const [lastBed, setLastBed] = useState(lastNight?.bedtime !== null && lastNight?.bedtime !== undefined ? formatHM(lastNight.bedtime) : '');

  const save = async () => {
    await store.put('dailyReviews', { id: date, date, energy: energy ? Number(energy) : null, learned, improve, top3, notes, updatedAt: nowIso() });
    const b = parseHM(lastBed), w = parseHM(wake);
    if (b !== null || w !== null) {
      const hours = b !== null && w !== null ? Math.round(((w > b ? w - b : 1440 - b + w) / 60) * 10) / 10 : null;
      await store.put('sleep', { id: date, date, bedtime: b, wake: w, hours, note: lastNight?.note ?? '', updatedAt: nowIso() });
    }
    const planned = parseHM(bed);
    if (planned !== null) await store.put('sleep', { id: sleepId, date: sleepId, bedtime: planned, wake: prevSleep?.wake ?? null, hours: prevSleep?.hours ?? null, note: prevSleep?.note ?? 'planned bedtime', updatedAt: nowIso() });
    if (addTasks) {
      const existing = Object.values(s.col.tasks).filter((t) => t.recurrence.type === 'once' && t.recurrence.date === addDays(date, 1) && t.tags.includes('top3'));
      for (const [i, t] of top3.entries()) {
        if (!t.trim() || existing.some((e) => e.title === t.trim())) continue;
        await saveTask(newTask({ title: t, recurrence: { type: 'once', date: addDays(date, 1) }, tags: ['top3'], priority: 2, order: i }));
      }
    }
    toast('Review saved');
    history.back();
  };

  return (
    <div className="stack">
      <BackLink href="#/today" />
      <h1>Evening review · {formatHuman(date)}</h1>
      <p className="muted">All optional. A few words is plenty.</p>
      <div className="card stack">
        <Field label="Energy today">
          <Segmented value={energy} onChange={setEnergy} label="Energy" options={[{ value: '1', label: '1' }, { value: '2', label: '2' }, { value: '3', label: '3' }, { value: '4', label: '4' }, { value: '5', label: '5' }]} />
        </Field>
        <Field label="One thing I learned">
          <input type="text" value={learned} onChange={(e) => setLearned(e.target.value)} />
        </Field>
        <Field label="One small improvement for tomorrow">
          <input type="text" value={improve} onChange={(e) => setImprove(e.target.value)} />
        </Field>
        <fieldset style={{ border: 0, padding: 0 }} className="stack-sm">
          <legend className="muted" style={{ fontWeight: 600, fontSize: '0.85rem' }}>
            Tomorrow’s top 3
          </legend>
          {top3.map((t, i) => (
            <input key={i} type="text" aria-label={`Top priority ${i + 1}`} value={t} onChange={(e) => setTop3(top3.map((x, j) => (j === i ? e.target.value : x)))} />
          ))}
          <label className="check">
            <input type="checkbox" checked={addTasks} onChange={(e) => setAddTasks(e.target.checked)} />
            Add them as tasks for tomorrow
          </label>
        </fieldset>
      </div>
      <div className="card stack">
        <h2>Sleep</h2>
        <p className="muted">Optional log. Planning target: around 8 hours of sleep opportunity.</p>
        <div className="grid-2">
          <Field label="Last night: bedtime">
            <input type="time" value={lastBed} onChange={(e) => setLastBed(e.target.value)} />
          </Field>
          <Field label="This morning: wake">
            <input type="time" value={wake} onChange={(e) => setWake(e.target.value)} />
          </Field>
        </div>
        <Field label="Tonight’s planned bedtime">
          <input type="time" value={bed} onChange={(e) => setBed(e.target.value)} />
        </Field>
      </div>
      <Field label="Notes (optional)">
        <textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
      </Field>
      <button type="button" className="btn primary big" onClick={() => void save()}>
        Save review
      </button>
    </div>
  );
}
