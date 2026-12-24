import { useState } from 'react';
import { useToday } from '../../app/hooks';
import { BackLink, Icon, SectionTitle, Tick } from '../../components/ui';
import { diffDays, formatHuman } from '../../domain/date';
import { store, uid, useAppState } from '../../storage/store';
import type { GroomingItem } from '../../storage/schema';

const CADENCE_DAYS: Record<GroomingItem['cadence'], number | null> = { daily: 1, weekly: 7, monthly: 30, 'as-needed': null };

export default function GroomingPage() {
  const s = useAppState();
  const { today } = useToday();
  const items = s.kv.grooming;
  const [title, setTitle] = useState('');
  const [cadence, setCadence] = useState<GroomingItem['cadence']>('weekly');

  const save = (next: GroomingItem[]) => void store.setKV('grooming', next);
  const due = (g: GroomingItem) => {
    const d = CADENCE_DAYS[g.cadence];
    if (d === null) return false;
    return !g.lastDone || diffDays(g.lastDone, today) >= d;
  };

  return (
    <div className="stack">
      <BackLink href="#/train" label="Train" />
      <h1>Grooming</h1>
      <div className="card stack-sm">
        <h2>Look you’re working towards</h2>
        <ul style={{ margin: 0, paddingLeft: 18 }}>
          <li>
            <strong>Hair:</strong> short buzz-style cut with subtly tapered sides. Ask a barber to suit it to your own hairline and head shape, and to show you the length before cutting. Common starting points people discuss are a #2–#4 guard on top with shorter sides — treat that only as a conversation starter, not a prescription.
          </li>
          <li>
            <strong>Beard:</strong> short, neatly outlined beard along the jaw, keeping your natural density and natural cheek line. Clean neckline (roughly a finger or two above the Adam’s apple). No forced sharp angles or over-trimming.
          </li>
          <li>
            <strong>Moustache:</strong> trimmed and blended into the beard, kept just above the lip line.
          </li>
          <li>
            <strong>Skin & teeth:</strong> gentle cleanser, moisturiser if dry, sunscreen for longer daylight exposure, brush twice daily. No bleaching or “miracle” products, no unverified supplements.
          </li>
        </ul>
        <small className="faint">Grooming changes how a face reads; it doesn’t change bone structure, and it isn’t needed to deserve respect.</small>
        {!s.kv.settings.hideReferenceBoard && (
          <a className="btn small" href="#/progress/references" style={{ alignSelf: 'flex-start' }}>
            Your private grooming reference
          </a>
        )}
      </div>
      <SectionTitle title="Checklist" />
      <div className="card list">
        {items.filter((g) => g.enabled).map((g) => (
          <div key={g.id} className={`list-item ${g.lastDone === today ? 'done' : ''}`}>
            <Tick checked={g.lastDone === today} label={`Done today: ${g.title}`} onChange={() => save(items.map((x) => (x.id === g.id ? { ...x, lastDone: x.lastDone === today ? null : today } : x)))} />
            <div className="main">
              <div className="t">{g.title}</div>
              <div className="s">
                {g.cadence}
                {g.lastDone ? ` · last ${formatHuman(g.lastDone)}` : ' · not done yet'}
                {due(g) && g.cadence !== 'daily' ? ' · due' : ''}
              </div>
            </div>
            <button type="button" className="icon-btn" aria-label={`Remove ${g.title}`} onClick={() => save(items.map((x) => (x.id === g.id ? { ...x, enabled: false } : x)))}>
              <Icon name="trash" size={18} />
            </button>
          </div>
        ))}
      </div>
      <form
        className="card row wrap"
        onSubmit={(e) => {
          e.preventDefault();
          if (!title.trim()) return;
          save([...items, { id: uid('g'), title: title.trim(), cadence, lastDone: null, enabled: true }]);
          setTitle('');
        }}
      >
        <input type="text" placeholder="Add a checklist item" aria-label="New grooming item" value={title} onChange={(e) => setTitle(e.target.value)} style={{ flex: '1 1 180px' }} />
        <select aria-label="How often" value={cadence} onChange={(e) => setCadence(e.target.value as GroomingItem['cadence'])} style={{ width: 130 }}>
          <option value="daily">daily</option>
          <option value="weekly">weekly</option>
          <option value="monthly">monthly</option>
          <option value="as-needed">as needed</option>
        </select>
        <button type="submit" className="btn">
          Add
        </button>
      </form>
      {items.some((g) => !g.enabled) && (
        <button type="button" className="btn ghost small" onClick={() => save(items.map((g) => ({ ...g, enabled: true })))}>
          Restore removed items
        </button>
      )}
      <p className="faint">Never required daily: haircuts and beard trims are weekly or as needed. No daily face photos.</p>
    </div>
  );
}
