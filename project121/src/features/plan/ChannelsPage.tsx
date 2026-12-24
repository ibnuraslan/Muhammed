import { useState } from 'react';
import { useToday } from '../../app/hooks';
import { toast, toastUndo } from '../../components/Toast';
import { BackLink, Field, Icon, SectionTitle, Sheet, downloadFile } from '../../components/ui';
import { diffDays, formatHuman } from '../../domain/date';
import { CHANNEL_STAGES, type Channel, type ChannelStage, type ContentItem } from '../../storage/schema';
import { toCsv } from '../../storage/backup';
import { nowIso, store, uid, useAppState } from '../../storage/store';

function ItemEditor({ item, channels, onClose }: { item: ContentItem; channels: Channel[]; onClose: () => void }) {
  const [d, setD] = useState(item);
  const [newCheck, setNewCheck] = useState('');
  const [addMin, setAddMin] = useState('');
  const save = async () => {
    if (!d.title.trim()) return toast('Title is required', { kind: 'error' });
    await store.put('content', { ...d, title: d.title.trim(), updatedAt: nowIso() });
    onClose();
  };
  return (
    <Sheet title={item.title ? 'Edit content' : 'New content item'} onClose={onClose}>
      <div className="stack">
        <Field label="Title (required)">
          <input type="text" value={d.title} onChange={(e) => setD({ ...d, title: e.target.value })} />
        </Field>
        <div className="grid-2">
          <Field label="Channel">
            <select value={d.channelId} onChange={(e) => setD({ ...d, channelId: e.target.value })}>
              {channels.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </Field>
          <Field label="Stage">
            <select value={d.stage} onChange={(e) => setD({ ...d, stage: e.target.value as ChannelStage })}>
              {CHANNEL_STAGES.map((st) => <option key={st} value={st}>{st}</option>)}
            </select>
          </Field>
          <Field label="Due">
            <input type="date" value={d.due ?? ''} onChange={(e) => setD({ ...d, due: e.target.value || null })} />
          </Field>
          <Field label="Publish / scheduled date">
            <input type="date" value={d.publishDate ?? ''} onChange={(e) => setD({ ...d, publishDate: e.target.value || null })} />
          </Field>
          <Field label="Estimated minutes">
            <input type="number" min={0} value={d.estMin ?? ''} onChange={(e) => setD({ ...d, estMin: e.target.value ? Number(e.target.value) : null })} />
          </Field>
          <Field label="Priority">
            <select value={d.priority} onChange={(e) => setD({ ...d, priority: Number(e.target.value) as 1 | 2 | 3 })}>
              <option value={1}>High</option>
              <option value={2}>Normal</option>
              <option value={3}>Low</option>
            </select>
          </Field>
        </div>
        <div className="row">
          <span className="grow muted">Time spent: {d.spentMin} min</span>
          <input type="number" min={1} aria-label="Add minutes spent" placeholder="+ min" value={addMin} onChange={(e) => setAddMin(e.target.value)} style={{ width: 90 }} />
          <button type="button" className="btn small" onClick={() => { const n = Number(addMin); if (n > 0) setD({ ...d, spentMin: d.spentMin + n }); setAddMin(''); }}>
            Add
          </button>
        </div>
        <div className="stack-sm">
          <span className="muted">Checklist</span>
          {d.checklist.map((c) => (
            <label key={c.id} className="check">
              <input type="checkbox" checked={c.done} onChange={() => setD({ ...d, checklist: d.checklist.map((x) => (x.id === c.id ? { ...x, done: !x.done } : x)) })} />
              {c.title}
            </label>
          ))}
          <div className="row">
            <input type="text" placeholder="Add checklist item" aria-label="New checklist item" value={newCheck} onChange={(e) => setNewCheck(e.target.value)} />
            <button type="button" className="btn small" onClick={() => { if (newCheck.trim()) setD({ ...d, checklist: [...d.checklist, { id: uid('c'), title: newCheck.trim(), done: false }] }); setNewCheck(''); }}>
              Add
            </button>
          </div>
        </div>
        <Field label="Notes">
          <textarea value={d.notes} onChange={(e) => setD({ ...d, notes: e.target.value })} />
        </Field>
        <div className="row" style={{ justifyContent: 'flex-end' }}>
          {item.title && (
            <button
              type="button"
              className="btn danger"
              onClick={() => {
                void store.put('content', { ...item, deletedAt: nowIso(), updatedAt: nowIso() });
                toastUndo('Content item deleted', () => void store.put('content', { ...item, deletedAt: null, updatedAt: nowIso() }));
                onClose();
              }}
            >
              Delete
            </button>
          )}
          <button type="button" className="btn primary" onClick={() => void save()}>
            Save
          </button>
        </div>
      </div>
    </Sheet>
  );
}

function ChannelEditor({ ch, onClose }: { ch: Channel; onClose: () => void }) {
  const [d, setD] = useState(ch);
  return (
    <Sheet title="Channel settings" onClose={onClose}>
      <div className="stack">
        <Field label="Name">
          <input type="text" value={d.name} onChange={(e) => setD({ ...d, name: e.target.value })} />
        </Field>
        <div className="grid-2">
          <Field label="Type">
            <select value={d.type} onChange={(e) => setD({ ...d, type: e.target.value as Channel['type'] })}>
              <option value="scheduled">Scheduled / low-maintenance</option>
              <option value="active">Active production</option>
            </select>
          </Field>
          <Field label="Weekly time budget (min)">
            <input type="number" min={0} value={d.weeklyBudgetMin} onChange={(e) => setD({ ...d, weeklyBudgetMin: Number(e.target.value) || 0 })} />
          </Field>
          <Field label="Publishing frequency">
            <input type="text" value={d.frequency} onChange={(e) => setD({ ...d, frequency: e.target.value })} />
          </Field>
          <Field label="Check every (days)">
            <input type="number" min={1} value={d.checkEveryDays} onChange={(e) => setD({ ...d, checkEveryDays: Math.max(1, Number(e.target.value) || 7) })} />
          </Field>
          <Field label="Queue scheduled until">
            <input type="date" value={d.queuedUntil ?? ''} onChange={(e) => setD({ ...d, queuedUntil: e.target.value || null })} />
          </Field>
        </div>
        <Field label="Next action">
          <input type="text" value={d.nextAction} onChange={(e) => setD({ ...d, nextAction: e.target.value })} />
        </Field>
        <Field label="Notes">
          <textarea value={d.notes} onChange={(e) => setD({ ...d, notes: e.target.value })} />
        </Field>
        <button type="button" className="btn primary" onClick={() => { void store.put('channels', { ...d, updatedAt: nowIso() }); onClose(); }}>
          Save
        </button>
      </div>
    </Sheet>
  );
}

export default function ChannelsPage() {
  const s = useAppState();
  const { today } = useToday();
  const channels = Object.values(s.col.channels).filter((c) => !c.archived).sort((a, b) => a.order - b.order);
  const items = Object.values(s.col.content).filter((c) => !c.deletedAt);
  const [filter, setFilter] = useState<string>('all');
  const [editItem, setEditItem] = useState<ContentItem | null>(null);
  const [editCh, setEditCh] = useState<Channel | null>(null);
  const shown = items.filter((i) => filter === 'all' || i.channelId === filter);
  const active = channels.filter((c) => c.type === 'active');
  const weeklyActiveBudget = active.reduce((n, c) => n + c.weeklyBudgetMin, 0);

  const newItem = (channelId: string): ContentItem => ({
    id: uid('content'), channelId, title: '', stage: 'Idea', due: null, publishDate: null, estMin: 30, spentMin: 0, priority: 2,
    checklist: [], notes: '', deletedAt: null, createdAt: nowIso(), updatedAt: nowIso(),
  });

  const move = (i: ContentItem, dir: -1 | 1) => {
    const idx = CHANNEL_STAGES.indexOf(i.stage) + dir;
    if (idx < 0 || idx >= CHANNEL_STAGES.length) return;
    void store.put('content', { ...i, stage: CHANNEL_STAGES[idx], updatedAt: nowIso() });
  };

  const exportCsv = () => {
    const rows = [['channel', 'title', 'stage', 'due', 'publish_date', 'est_min', 'spent_min', 'priority', 'notes'], ...items.map((i) => [s.col.channels[i.channelId]?.name ?? '', i.title, i.stage, i.due, i.publishDate, i.estMin, i.spentMin, i.priority, i.notes])];
    downloadFile('project121-content.csv', toCsv(rows), 'text/csv');
  };

  // Current task: the highest-priority unfinished item by due date across active channels.
  const current = items
    .filter((i) => i.stage !== 'Published' && i.stage !== 'Schedule')
    .sort((a, b) => a.priority - b.priority || (a.due ?? '9999').localeCompare(b.due ?? '9999'))[0];

  return (
    <div className="stack">
      <BackLink href="#/plan" label="Plan" />
      <h1>Channels</h1>
      <p className="muted">Workflow only — no logins, posting or tokens. Time shown is what you record.</p>
      {weeklyActiveBudget > 5 * 30 + 60 && (
        <div className="banner warn">
          Active channels budget {weeklyActiveBudget} min/week, more than a 30-minute weekday block plus a day-off batch session fits. Consider batching on a free day, fewer items, or delegating — the planner won’t take time from sleep, prayer or office.
        </div>
      )}
      {current && (
        <div className="card accent">
          <small className="muted">Current priority task</small>
          <h3>{current.title}</h3>
          <small className="muted">
            {s.col.channels[current.channelId]?.name} · {current.stage}
            {current.due ? ` · due ${formatHuman(current.due)}` : ''}
          </small>
          <div className="row" style={{ marginTop: 6 }}>
            <button type="button" className="btn small" onClick={() => setEditItem(current)}>Open</button>
            <button type="button" className="btn small" onClick={() => move(current, 1)}>Next stage →</button>
          </div>
        </div>
      )}
      <SectionTitle title="Channels" />
      <div className="stack-sm">
        {channels.map((c) => {
          const due = c.lastCheck ? diffDays(c.lastCheck, today) >= c.checkEveryDays : true;
          const queueLow = c.queuedUntil ? diffDays(today, c.queuedUntil) < 7 : c.type === 'scheduled';
          const backlog = items.filter((i) => i.channelId === c.id && i.stage !== 'Published').length;
          return (
            <div key={c.id} className="card">
              <div className="row between">
                <div className="grow">
                  <strong>{c.name}</strong> <span className="badge">{c.type}</span>
                  <br />
                  <small className="muted">
                    {c.frequency} · {c.weeklyBudgetMin} min/week · {backlog} in progress
                    {c.queuedUntil ? ` · queued to ${formatHuman(c.queuedUntil)}` : ''}
                  </small>
                </div>
                <button type="button" className="icon-btn" aria-label={`Edit ${c.name}`} onClick={() => setEditCh(c)}>
                  <Icon name="edit" />
                </button>
              </div>
              <p style={{ margin: '6px 0' }}>Next: {c.nextAction || '—'}</p>
              <div className="row wrap">
                {c.type === 'scheduled' && (
                  <button type="button" className={`btn small ${due ? 'primary' : ''}`} onClick={() => { void store.put('channels', { ...c, lastCheck: today, updatedAt: nowIso() }); toast(`${c.name}: queue checked`); }}>
                    {due ? 'Queue check due — mark checked' : `Checked ${c.lastCheck ? formatHuman(c.lastCheck) : ''}`}
                  </button>
                )}
                {c.type === 'scheduled' && queueLow && <span className="badge warm">queue under 7 days or unknown</span>}
                <button type="button" className="btn small" onClick={() => setEditItem(newItem(c.id))}>
                  <Icon name="plus" size={16} /> Content
                </button>
              </div>
            </div>
          );
        })}
      </div>

      <SectionTitle title="Workflow board" action={<button type="button" className="btn small ghost" onClick={exportCsv}>Export CSV</button>} />
      <div className="chips" role="group" aria-label="Filter by channel">
        <button type="button" className="chip" aria-pressed={filter === 'all'} onClick={() => setFilter('all')}>All</button>
        {channels.map((c) => (
          <button key={c.id} type="button" className="chip" aria-pressed={filter === c.id} onClick={() => setFilter(c.id)}>{c.name}</button>
        ))}
      </div>
      {CHANNEL_STAGES.map((stage) => {
        const list = shown.filter((i) => i.stage === stage).sort((a, b) => a.priority - b.priority || (a.due ?? '9').localeCompare(b.due ?? '9'));
        return (
          <div key={stage}>
            <h3 className="muted" style={{ margin: '10px 2px 4px', fontSize: '0.85rem' }}>
              {stage} ({list.length})
            </h3>
            {list.length > 0 && (
              <div className="card list">
                {list.map((i) => (
                  <div key={i.id} className="list-item">
                    <button type="button" className="main btn ghost" style={{ justifyContent: 'flex-start', textAlign: 'left', padding: 0, whiteSpace: 'normal', height: 'auto' }} onClick={() => setEditItem(i)}>
                      <span>
                        <span className="t">{i.title}</span>
                        <br />
                        <span className="s">
                          {s.col.channels[i.channelId]?.name}
                          {i.due ? ` · due ${formatHuman(i.due)}` : ''}
                          {i.estMin ? ` · est ${i.estMin}m` : ''}
                          {i.spentMin ? ` · spent ${i.spentMin}m` : ''}
                          {i.checklist.length ? ` · ${i.checklist.filter((c) => c.done).length}/${i.checklist.length}` : ''}
                        </span>
                      </span>
                    </button>
                    <button type="button" className="icon-btn" aria-label="Previous stage" disabled={stage === CHANNEL_STAGES[0]} onClick={() => move(i, -1)}>
                      <Icon name="back" size={18} />
                    </button>
                    <button type="button" className="icon-btn" aria-label="Next stage" disabled={stage === 'Published'} onClick={() => move(i, 1)}>
                      <Icon name="next" size={18} />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        );
      })}
      {editItem && <ItemEditor item={editItem} channels={channels} onClose={() => setEditItem(null)} />}
      {editCh && <ChannelEditor ch={editCh} onClose={() => setEditCh(null)} />}
    </div>
  );
}
