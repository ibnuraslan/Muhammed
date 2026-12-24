import { useState } from 'react';
import { useToday } from '../../app/hooks';
import { LineChart } from '../../components/charts';
import { toastUndo } from '../../components/Toast';
import { BackLink, Field, Icon, SectionTitle, Toggle } from '../../components/ui';
import { formatHuman } from '../../domain/date';
import type { Measurement } from '../../storage/schema';
import { nowIso, store, uid, useAppState } from '../../storage/store';

const KINDS: { id: Measurement['kind']; label: string; units: Measurement['unit'][] }[] = [
  { id: 'height', label: 'Height', units: ['cm', 'in'] },
  { id: 'weight', label: 'Weight', units: ['kg', 'lb'] },
  { id: 'waist', label: 'Waist', units: ['cm', 'in'] },
  { id: 'chest', label: 'Chest', units: ['cm', 'in'] },
  { id: 'arm', label: 'Upper arm', units: ['cm', 'in'] },
];

/** Optional private measurements. Observations only — no goals, forecasts or progress bars. */
export default function BodyJournal() {
  const s = useAppState();
  const { today } = useToday();
  const settings = s.kv.settings;
  const [kind, setKind] = useState<Measurement['kind']>(settings.showHeightJournal ? 'height' : 'weight');
  const k = KINDS.find((x) => x.id === kind)!;
  const [value, setValue] = useState('');
  const [unit, setUnit] = useState<Measurement['unit']>(k.units[0]);
  const [method, setMethod] = useState('');
  const [time, setTime] = useState('morning');
  const [note, setNote] = useState('');
  const [date, setDate] = useState(today);
  const list = Object.values(s.col.measurements).filter((m) => m.kind === kind).sort((a, b) => a.date.localeCompare(b.date));

  if (settings.hideAppearance) {
    return (
      <div className="stack">
        <BackLink href="#/progress" label="Progress" />
        <div className="card">
          <h2>Body measurements are hidden</h2>
          <button type="button" className="btn" onClick={() => void store.setKV('settings', { ...settings, hideAppearance: false })}>Show them</button>
        </div>
      </div>
    );
  }

  const save = async (notMeasured = false) => {
    const v = notMeasured ? null : Number(value);
    if (!notMeasured && !(v! > 0)) return;
    const rec: Measurement = { id: uid('m'), date, kind, value: v, unit, method: method.trim(), timeOfDay: time, note: note.trim() || (notMeasured ? 'not measured' : ''), updatedAt: nowIso() };
    await store.put('measurements', rec);
    setValue('');
    setNote('');
  };

  return (
    <div className="stack">
      <BackLink href="#/progress" label="Progress" />
      <h1>Body journal</h1>
      <p className="muted">Optional and private. These numbers are observations, not goals — they never affect your daily score.</p>
      <div className="chips" role="group" aria-label="Measurement">
        {KINDS.filter((x) => x.id !== 'height' || settings.showHeightJournal).map((x) => (
          <button key={x.id} type="button" className="chip" aria-pressed={kind === x.id} onClick={() => { setKind(x.id); setUnit(x.units[0]); }}>{x.label}</button>
        ))}
      </div>
      {kind === 'height' && (
        <div className="card stack-sm">
          <h2>Posture & Mobility height journal</h2>
          <p className="muted" style={{ margin: 0 }}>
            Measure at most monthly, without shoes, back to a flat wall (or a stadiometer), at the same time of day, with the same method. Height naturally varies by around 1 cm or more through the day (taller in the morning), so small changes are usually measurement variation or posture — not bone growth. Adult bones don’t lengthen once growth plates have closed, and posture work cannot add inches.
          </p>
          <p className="muted" style={{ margin: 0 }}>
            If you think you may still be growing or have concerns about growth, a doctor can assess this properly (for example with an endocrinology referral). No supplement, stretch or exercise reopens growth plates.
          </p>
        </div>
      )}
      <div className="card stack">
        <div className="grid-2">
          <Field label="Date"><input type="date" value={date} onChange={(e) => setDate(e.target.value)} /></Field>
          <Field label={`Value (${unit})`}>
            <div className="row">
              <input type="number" inputMode="decimal" step="0.1" value={value} onChange={(e) => setValue(e.target.value)} />
              <select aria-label="Unit" value={unit} onChange={(e) => setUnit(e.target.value as Measurement['unit'])} style={{ width: 80 }}>
                {k.units.map((u) => <option key={u} value={u}>{u}</option>)}
              </select>
            </div>
          </Field>
          <Field label="Method"><input type="text" placeholder={kind === 'height' ? 'wall + book, no shoes' : 'same scale, after waking'} value={method} onChange={(e) => setMethod(e.target.value)} /></Field>
          <Field label="Time of day">
            <select value={time} onChange={(e) => setTime(e.target.value)}>
              <option value="morning">Morning</option>
              <option value="afternoon">Afternoon</option>
              <option value="evening">Evening</option>
            </select>
          </Field>
        </div>
        <Field label="Note"><input type="text" value={note} onChange={(e) => setNote(e.target.value)} /></Field>
        <div className="row">
          <button type="button" className="btn primary" disabled={!(Number(value) > 0)} onClick={() => void save()}>Save</button>
          <button type="button" className="btn ghost" onClick={() => void save(true)}>Mark “not measured”</button>
        </div>
      </div>
      <SectionTitle title={`${k.label} log`} />
      <div className="card stack-sm">
        <LineChart data={list.filter((m) => m.unit === unit).map((m) => ({ label: formatHuman(m.date, { weekday: false }), value: m.value }))} title={k.label} unit={unit} />
        <div className="list">
          {list.length === 0 && <p className="muted">No entries.</p>}
          {[...list].reverse().map((m) => (
            <div key={m.id} className="list-item" style={{ minHeight: 44 }}>
              <span className="main">
                {formatHuman(m.date, { year: true })}: {m.value === null ? 'not measured' : `${m.value} ${m.unit}`}
                <br />
                <span className="s">{[m.timeOfDay, m.method, m.note].filter(Boolean).join(' · ')}</span>
              </span>
              <button type="button" className="icon-btn" aria-label="Delete entry" onClick={() => { void store.remove('measurements', [m.id]); toastUndo('Entry deleted', () => void store.put('measurements', m)); }}>
                <Icon name="trash" size={18} />
              </button>
            </div>
          ))}
        </div>
        <small className="faint">No predictions or trend lines toward any target are shown.</small>
      </div>
      <Toggle checked={settings.showHeightJournal} onChange={(v) => void store.setKV('settings', { ...settings, showHeightJournal: v })} label="Show the height journal" />
      <button type="button" className="btn small ghost" onClick={() => void store.setKV('settings', { ...settings, hideAppearance: true })} style={{ alignSelf: 'flex-start' }}>Hide body measurements entirely</button>
    </div>
  );
}
