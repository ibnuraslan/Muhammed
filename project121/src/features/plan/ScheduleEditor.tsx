import { useState } from 'react';
import { toast } from '../../components/Toast';
import { BackLink, Confirm, Field, Icon, SectionTitle } from '../../components/ui';
import { DEFAULT_TEMPLATES } from '../../content/schedules';
import { formatDuration, formatHM, parseHM, WEEKDAY_LONG } from '../../domain/date';
import { blockDuration, validateTemplate, type ActivityKind, type BlockCategory, type ScheduleTemplate, type TemplateBlock } from '../../domain/schedule';
import { store, uid, useAppState } from '../../storage/store';

const CATS: BlockCategory[] = ['sleep', 'prayer', 'office', 'meal', 'hygiene', 'commute', 'training', 'language', 'channel', 'planning', 'personal', 'buffer', 'recovery'];
const ACTIVITIES: (ActivityKind | '')[] = ['', 'workout', 'lang-ar', 'lang-en', 'lang-secondary', 'channel', 'channel-check', 'plan-tomorrow', 'mobility', 'review'];

function BlockRow({ b, onChange, onDelete }: { b: TemplateBlock; onChange: (b: TemplateBlock) => void; onDelete: () => void }) {
  const [start, setStart] = useState(formatHM(b.start));
  const [end, setEnd] = useState(formatHM(b.end));
  return (
    <div className="card tight stack-sm">
      <div className="row">
        <input type="text" aria-label="Block title" value={b.title} onChange={(e) => onChange({ ...b, title: e.target.value })} />
        <button type="button" className="icon-btn" aria-label={`Delete ${b.title}`} onClick={onDelete}>
          <Icon name="trash" size={18} />
        </button>
      </div>
      <div className="grid-2">
        <Field label="Start">
          <input type="time" value={start} onChange={(e) => { setStart(e.target.value); const v = parseHM(e.target.value); if (v !== null) onChange({ ...b, start: v }); }} />
        </Field>
        <Field label={`End${b.end <= b.start ? ' (next day)' : ''}`}>
          <input type="time" value={end} onChange={(e) => { setEnd(e.target.value); const v = parseHM(e.target.value); if (v !== null) onChange({ ...b, end: v }); }} />
        </Field>
      </div>
      <div className="row wrap">
        <select aria-label="Category" value={b.category} onChange={(e) => onChange({ ...b, category: e.target.value as BlockCategory })} style={{ width: 140 }}>
          {CATS.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <select aria-label="Linked activity" value={b.activity ?? ''} onChange={(e) => onChange({ ...b, activity: (e.target.value || undefined) as ActivityKind | undefined, fixed: e.target.value ? false : b.fixed })} style={{ width: 160 }}>
          {ACTIVITIES.map((a) => <option key={a} value={a}>{a ? `activity: ${a}` : 'no activity'}</option>)}
        </select>
        <label className="check" style={{ minHeight: 36 }}>
          <input type="checkbox" checked={b.fixed} onChange={(e) => onChange({ ...b, fixed: e.target.checked })} />
          Fixed anchor
        </label>
        <label className="check" style={{ minHeight: 36 }}>
          <input type="checkbox" checked={b.protected} onChange={(e) => onChange({ ...b, protected: e.target.checked })} />
          Protected
        </label>
      </div>
      {!b.fixed && (
        <small className="faint">
          Flexible: can shift within ±90 min{b.minDuration ? `, or shorten to ${b.minDuration} min` : ''} if needed. {formatDuration(blockDuration(b))}
        </small>
      )}
    </div>
  );
}

export default function ScheduleEditor() {
  const s = useAppState();
  const sched = s.kv.schedule;
  const [tid, setTid] = useState(sched.templates[0]?.id ?? 'workday');
  const tpl = sched.templates.find((t) => t.id === tid) ?? sched.templates[0];
  const [draft, setDraft] = useState<ScheduleTemplate>(tpl);
  const [resetAsk, setResetAsk] = useState(false);
  const errors = validateTemplate(draft);
  const dirty = JSON.stringify(draft) !== JSON.stringify(tpl);

  const choose = (id: string) => {
    setTid(id);
    setDraft(sched.templates.find((t) => t.id === id)!);
  };
  const save = () => {
    if (errors.length) return;
    const blocks = [...draft.blocks].sort((a, b) => a.start - b.start);
    void store.setKV('schedule', { ...sched, templates: sched.templates.map((t) => (t.id === draft.id ? { ...draft, blocks } : t)) });
    toast('Template saved');
  };
  const sleepBlock = draft.blocks.find((b) => b.category === 'sleep' && b.end < b.start);

  return (
    <div className="stack">
      <BackLink href="#/plan" label="Plan" />
      <h1>Schedule templates</h1>
      <Field label="Template">
        <select value={tid} onChange={(e) => choose(e.target.value)}>
          {sched.templates.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
        </select>
      </Field>
      <div className="card stack-sm">
        <Field label="Name">
          <input type="text" value={draft.name} onChange={(e) => setDraft({ ...draft, name: e.target.value })} />
        </Field>
        <small className="muted">{draft.description}</small>
        {sleepBlock && <small className="faint">Sleep opportunity: {formatDuration(blockDuration(sleepBlock))}{blockDuration(sleepBlock) < 420 ? ' — under 7 hours; consider an earlier bedtime.' : ''}</small>}
      </div>
      {errors.length > 0 && (
        <div className="banner danger" role="alert">
          <div className="grow">
            {errors.map((e) => <div key={e}>{e}</div>)}
          </div>
        </div>
      )}
      <div className="stack-sm">
        {[...draft.blocks].sort((a, b) => a.start - b.start).map((b) => (
          <BlockRow key={b.id} b={b} onChange={(nb) => setDraft({ ...draft, blocks: draft.blocks.map((x) => (x.id === b.id ? nb : x)) })} onDelete={() => setDraft({ ...draft, blocks: draft.blocks.filter((x) => x.id !== b.id) })} />
        ))}
      </div>
      <button type="button" className="btn" onClick={() => setDraft({ ...draft, blocks: [...draft.blocks, { id: uid('blk'), title: 'New block', start: 12 * 60, end: 12 * 60 + 30, category: 'personal', fixed: true, protected: false }] })}>
        <Icon name="plus" size={18} /> Add block
      </button>
      <div className="row" style={{ position: 'sticky', bottom: 'calc(var(--nav-h) + var(--safe-b) + 8px)', background: 'var(--bg)', padding: '8px 0' }}>
        <button type="button" className="btn ghost" disabled={!dirty} onClick={() => setDraft(tpl)}>
          Discard
        </button>
        <button type="button" className="btn primary grow" disabled={!dirty || errors.length > 0} onClick={save}>
          {errors.length ? 'Fix conflicts to save' : 'Save template'}
        </button>
      </div>

      <SectionTitle title="Weekday defaults" />
      <div className="card stack-sm">
        {WEEKDAY_LONG.map((d, i) => (
          <label key={d} className="row between" style={{ minHeight: 44 }}>
            <span>{d}</span>
            <select value={sched.weekdayMap[i]} onChange={(e) => void store.setKV('schedule', { ...sched, weekdayMap: { ...sched.weekdayMap, [i]: e.target.value } })} style={{ width: 200 }}>
              {sched.templates.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
            </select>
          </label>
        ))}
        <small className="faint">Override a single date from Plan › Day plan (e.g. travel, illness, fasting, day off).</small>
      </div>
      {Object.keys(sched.overrides).length > 0 && (
        <>
          <SectionTitle title="Date overrides" />
          <div className="card list">
            {Object.entries(sched.overrides).sort().map(([d, id]) => (
              <div key={d} className="list-item">
                <span className="main">{d} → {sched.templates.find((t) => t.id === id.replace('#mvd', ''))?.name ?? id}{id.endsWith('#mvd') ? ' (minimum viable day)' : ''}</span>
                <button type="button" className="btn small ghost" onClick={() => { const o = { ...sched.overrides }; delete o[d]; void store.setKV('schedule', { ...sched, overrides: o }); }}>
                  Remove
                </button>
              </div>
            ))}
          </div>
        </>
      )}
      <button type="button" className="btn ghost small" onClick={() => setResetAsk(true)}>
        Restore this template to the default example
      </button>
      {resetAsk && (
        <Confirm
          title="Restore default?"
          body={<p>This replaces “{tpl.name}” with the original example times. Your logs are unaffected.</p>}
          confirmLabel="Restore"
          onCancel={() => setResetAsk(false)}
          onConfirm={() => {
            const def = DEFAULT_TEMPLATES.find((t) => t.id === tpl.id);
            if (def) {
              void store.setKV('schedule', { ...sched, templates: sched.templates.map((t) => (t.id === def.id ? def : t)) });
              setDraft(def);
            }
            setResetAsk(false);
          }}
        />
      )}
    </div>
  );
}
