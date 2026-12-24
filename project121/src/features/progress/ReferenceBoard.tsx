import { useRef, useState } from 'react';
import { useToday } from '../../app/hooks';
import { BackLink, Confirm, Field, Icon, SectionTitle, Toggle } from '../../components/ui';
import { diffDays, formatHuman } from '../../domain/date';
import type { MediaMeta } from '../../storage/schema';
import { store, useAppState } from '../../storage/store';
import { deleteMedia, exportMedia, saveImage, useBlobUrl } from './media';

const SLOTS = [
  { id: 'face-current', title: '1 · My current face', note: 'Personal baseline — not a diagnostic image.' },
  { id: 'face-inspiration', title: '2 · Face inspiration', note: 'Inspiration only. Bone structure and identity are not something to copy.' },
  { id: 'grooming', title: '3 · Hair, beard & moustache reference', note: 'Buzz-style hair, short outlined beard, trimmed moustache — adapted to your own growth pattern.' },
  { id: 'physique', title: '4 · Physique inspiration', note: 'Long-term athletic direction, not a four-month promise. Lighting, posing, genetics and editing all affect photos.' },
] as const;

function Photo({ meta, alt }: { meta: MediaMeta; alt: string }) {
  const url = useBlobUrl(meta.id);
  return url ? <img src={url} alt={alt} /> : <span className="muted">Loading…</span>;
}

function Slot({ slot, meta, keepOriginal, onDelete }: { slot: (typeof SLOTS)[number]; meta?: MediaMeta; keepOriginal: boolean; onDelete: (m: MediaMeta) => void }) {
  const input = useRef<HTMLInputElement>(null);
  const s = useAppState();
  const { today } = useToday();
  return (
    <div className="stack-sm">
      <div className="photo-slot">
        {meta ? <Photo meta={meta} alt={slot.title} /> : <span className="muted" style={{ fontSize: '0.85rem' }}>{slot.title}<br />Empty</span>}
        {meta && <span className="cap">{slot.title}</span>}
      </div>
      <small className="faint">{slot.note}</small>
      <input ref={input} type="file" accept="image/*" hidden onChange={(e) => { const f = e.target.files?.[0]; if (f) void saveImage(f, { kind: 'reference', slot: slot.id, label: slot.title, date: today, keepOriginal, replace: meta }); e.target.value = ''; }} />
      <div className="row wrap">
        <button type="button" className="btn small" onClick={() => input.current?.click()} disabled={!s.kv.settings.mediaConsent}>
          {meta ? 'Replace' : 'Add photo'}
        </button>
        {meta && (
          <>
            <button type="button" className="icon-btn" aria-label={`Export ${slot.title}`} onClick={() => void exportMedia(meta)}>⤓</button>
            <button type="button" className="icon-btn" aria-label={`Delete ${slot.title}`} onClick={() => onDelete(meta)}><Icon name="trash" size={18} /></button>
          </>
        )}
      </div>
    </div>
  );
}

export default function ReferenceBoard() {
  const s = useAppState();
  const { today } = useToday();
  const settings = s.kv.settings;
  const [keepOriginal, setKeepOriginal] = useState(false);
  const [del, setDel] = useState<MediaMeta | null>(null);
  const [compare, setCompare] = useState<[string, string] | null>(null);
  const progInput = useRef<HTMLInputElement>(null);
  const media = Object.values(s.col.media);
  const refs = media.filter((m) => m.kind === 'reference');
  const progress = media.filter((m) => m.kind === 'progress').sort((a, b) => a.date.localeCompare(b.date));
  const lastProgress = progress[progress.length - 1];
  const photoDue = !lastProgress || diffDays(lastProgress.date, today) >= 21;

  if (settings.hideReferenceBoard) {
    return (
      <div className="stack">
        <BackLink href="#/progress" label="Progress" />
        <div className="card">
          <h2>Reference board is hidden</h2>
          <button type="button" className="btn" onClick={() => void store.setKV('settings', { ...settings, hideReferenceBoard: false })}>Show it</button>
        </div>
      </div>
    );
  }

  return (
    <div className="stack">
      <BackLink href="#/progress" label="Progress" />
      <h1>Private reference board</h1>
      <div className="banner info">
        <span className="grow">Photos stay in this browser on this phone only. They are never uploaded, never part of the website, and excluded from backups unless you choose “include media”. No face analysis, ratings, measurements or predicted transformations are made.</span>
      </div>
      {!settings.mediaConsent ? (
        <div className="card stack-sm">
          <p>Before adding photos: they’ll be stored unencrypted in this browser’s storage. Anyone using this unlocked phone could see them, and clearing browser data removes them.</p>
          <button type="button" className="btn primary" onClick={() => void store.setKV('settings', { ...settings, mediaConsent: true })}>I understand — enable private photos</button>
        </div>
      ) : (
        <Toggle checked={keepOriginal} onChange={setKeepOriginal} label="Keep original files (larger)" hint="Off: photos are resized on-device to at most 1600 px, keeping their orientation." />
      )}
      <div className="grid-2">
        {SLOTS.map((sl) => (
          <Slot key={sl.id} slot={sl} meta={refs.find((m) => m.slot === sl.id)} keepOriginal={keepOriginal} onDelete={setDel} />
        ))}
      </div>
      <small className="faint">Aspiration is not a target: the board is for direction and motivation. Progress is measured by what you actually do — training, consistency, skills and recovery.</small>

      <SectionTitle title="Progress photos (optional)" />
      <div className="card stack-sm">
        <p className="muted" style={{ margin: 0 }}>
          At most every 2–4 weeks. Same light, distance, angle, camera, posture, time of day and clothing; no filters or retouching. {photoDue && settings.mediaConsent ? 'A check-in photo is available if you want one.' : ''}
        </p>
        <input ref={progInput} type="file" accept="image/*" hidden onChange={(e) => { const f = e.target.files?.[0]; if (f) void saveImage(f, { kind: 'progress', slot: null, label: 'Progress photo', date: today, keepOriginal }); e.target.value = ''; }} />
        <button type="button" className="btn small" disabled={!settings.mediaConsent} onClick={() => progInput.current?.click()} style={{ alignSelf: 'flex-start' }}>
          <Icon name="camera" size={18} /> Add progress photo
        </button>
        <div className="grid-auto">
          {progress.map((m) => (
            <div key={m.id} className="stack-sm">
              <div className="photo-slot"><Photo meta={m} alt={`Progress photo ${m.date}`} /><span className="cap">{formatHuman(m.date)}</span></div>
              <div className="row">
                {settings.photoComparison && progress.length > 1 && (
                  <button type="button" className="btn small ghost" onClick={() => setCompare(compare ? [compare[0], m.id] : [m.id, ''])}>
                    {compare && compare[0] === m.id ? 'Selected' : compare ? 'Compare with this' : 'Compare'}
                  </button>
                )}
                <button type="button" className="icon-btn" aria-label="Delete photo" onClick={() => setDel(m)}><Icon name="trash" size={18} /></button>
              </div>
            </div>
          ))}
        </div>
        {compare && compare[1] && (
          <div className="card stack-sm">
            <strong>Side by side (your choice)</strong>
            <div className="grid-2">
              {compare.map((id) => {
                const m = progress.find((x) => x.id === id);
                return m ? <div key={id} className="photo-slot"><Photo meta={m} alt={`Progress ${m.date}`} /><span className="cap">{formatHuman(m.date)}</span></div> : null;
              })}
            </div>
            <button type="button" className="btn small" onClick={() => setCompare(null)}>Close comparison</button>
          </div>
        )}
        <Toggle checked={settings.photoComparison} onChange={(v) => void store.setKV('settings', { ...settings, photoComparison: v })} label="Allow side-by-side comparison" />
      </div>
      <Field label="Board visibility">
        <button type="button" className="btn small" onClick={() => void store.setKV('settings', { ...settings, hideReferenceBoard: true })}>Hide reference board</button>
      </Field>
      {del && (
        <Confirm title="Delete photo?" danger body={<p>This permanently removes the photo from this device.</p>} confirmLabel="Delete" onCancel={() => setDel(null)} onConfirm={() => { void deleteMedia(del); setDel(null); }} />
      )}
    </div>
  );
}
