import { useState } from 'react';
import { BackLink, Field, Icon, SectionTitle, Segmented, Toggle } from '../../components/ui';
import { toast } from '../../components/Toast';
import { formatHuman, isValidDate, isValidTimeZone } from '../../domain/date';
import { previewStartChange } from '../../domain/programme';
import { nowIso, store, useAppState } from '../../storage/store';
import type { AppSettings } from '../../storage/schema';

export default function SettingsPage() {
  const s = useAppState();
  const st = s.kv.settings;
  const p = s.kv.profile;
  const cfg = s.kv.programme;
  const set = (patch: Partial<AppSettings>) => void store.setKV('settings', { ...st, ...patch });
  const [newStart, setNewStart] = useState(cfg.startDate);
  const [tz, setTz] = useState(cfg.timezone);
  const logged = [...new Set([...Object.values(s.col.sessions).map((x) => x.date), ...Object.values(s.col.attempts).map((x) => x.date), ...Object.values(s.col.occurrences).map((x) => x.date).filter((d) => d !== 'inbox')])];
  const preview = isValidDate(newStart) && newStart !== cfg.startDate ? previewStartChange(cfg, newStart, logged) : null;
  const [fillers, setFillers] = useState(st.fillerPhrases.join(', '));

  return (
    <div className="stack">
      <BackLink href="#/today" label="Today" />
      <h1>Settings</h1>

      <SectionTitle title="Appearance" />
      <div className="card stack">
        <Field label="App name">
          <input type="text" maxLength={40} value={st.appName} onChange={(e) => set({ appName: e.target.value })} />
        </Field>
        <Field label="Theme">
          <Segmented value={st.theme} onChange={(v) => { set({ theme: v }); try { localStorage.setItem('p121-theme', v); } catch { /* ignore */ } }} label="Theme" options={[{ value: 'system', label: 'System' }, { value: 'light', label: 'Light' }, { value: 'dark', label: 'Dark' }]} />
        </Field>
        <Field label="Animations">
          <Segmented value={st.reducedMotion} onChange={(v) => set({ reducedMotion: v })} label="Reduced motion" options={[{ value: 'system', label: 'System' }, { value: 'on', label: 'Reduce (stills)' }, { value: 'off', label: 'Animate' }]} />
        </Field>
      </div>

      <SectionTitle title="Programme" />
      <div className="card stack">
        <div className="grid-2">
          <Field label="Start date (Day 1)">
            <input type="date" value={newStart} onChange={(e) => setNewStart(e.target.value)} />
          </Field>
          <Field label="Days">
            <input type="number" min={7} max={400} value={cfg.days} onChange={(e) => { const n = Number(e.target.value); if (n >= 7 && n <= 400) void store.setKV('programme', { ...cfg, days: n }); }} />
          </Field>
        </div>
        {preview && (
          <div className="banner warn stack-sm" style={{ flexDirection: 'column' }}>
            <span>
              New range: {formatHuman(newStart, { year: true })} → {formatHuman(preview.newEnd, { year: true })}; final review {formatHuman(preview.newFinal, { year: true })}. {preview.outside} logged date(s) would fall outside the programme. Nothing you logged is changed or deleted — records keep their real dates.
            </span>
            <div className="row">
              <button type="button" className="btn small primary" onClick={() => { void store.setKV('programme', { ...cfg, startDate: newStart, startDateHistory: [...cfg.startDateHistory, { from: cfg.startDate, to: newStart, changedAt: nowIso() }] }); toast('Start date changed'); }}>
                Apply
              </button>
              <button type="button" className="btn small ghost" onClick={() => setNewStart(cfg.startDate)}>Cancel</button>
            </div>
          </div>
        )}
        <Field label="Time zone (IANA)" hint="Changing it does not rewrite history; it only changes which date is “today”." error={tz && !isValidTimeZone(tz) ? 'Unknown time zone' : null}>
          <div className="row">
            <input type="text" value={tz} onChange={(e) => setTz(e.target.value.trim())} />
            <button type="button" className="btn small" disabled={!isValidTimeZone(tz) || tz === cfg.timezone} onClick={() => void store.setKV('programme', { ...cfg, timezone: tz })}>Save</button>
          </div>
        </Field>
        <a className="btn small" href="#/settings/onboarding">Re-run setup (profile, schedule, goals)</a>
      </div>

      <SectionTitle title="Health & safety (private)" />
      <div className="card stack">
        <Toggle checked={p.restriction.has} onChange={(v) => void store.setKV('profile', { ...p, restriction: { ...p.restriction, has: v } })} label="I have a clinician’s exercise restriction" />
        {p.restriction.has && <Toggle checked={p.restriction.cleared} onChange={(v) => void store.setKV('profile', { ...p, restriction: { ...p.restriction, cleared: v } })} label="I’m cleared for the planned home training" />}
        <Toggle checked={p.healthCheck.active} onChange={(v) => void store.setKV('profile', { ...p, healthCheck: { ...p.healthCheck, active: v } })} label="Remind me to get a symptom checked before strenuous training" />
        {p.healthCheck.active && (
          <>
            <Field label="Private note"><input type="text" value={p.healthCheck.note} onChange={(e) => void store.setKV('profile', { ...p, healthCheck: { ...p.healthCheck, note: e.target.value } })} /></Field>
            <Toggle checked={p.healthCheck.assessed} onChange={(v) => void store.setKV('profile', { ...p, healthCheck: { ...p.healthCheck, assessed: v } })} label="A clinician has assessed it and I’m OK to train normally" />
          </>
        )}
        <Field label="Injuries / areas to be careful with"><textarea value={p.injuries} onChange={(e) => void store.setKV('profile', { ...p, injuries: e.target.value })} /></Field>
        <Field label="Private health notes (stored only on this device)"><textarea value={p.healthNotes} onChange={(e) => void store.setKV('profile', { ...p, healthNotes: e.target.value })} /></Field>
        <a className="btn small" href="#/settings/evidence"><Icon name="shield" size={18} /> Evidence & Safety</a>
      </div>

      <SectionTitle title="Privacy of appearance & motivation" />
      <div className="card stack">
        <Toggle checked={st.hideReferenceBoard} onChange={(v) => set({ hideReferenceBoard: v })} label="Hide the private reference board" />
        <Toggle checked={st.hideAppearance} onChange={(v) => set({ hideAppearance: v })} label="Hide body measurements" />
        <Toggle checked={st.showHeightJournal} onChange={(v) => set({ showHeightJournal: v })} label="Show the height journal" hint="Observations only; no targets or predictions." />
        <Toggle checked={st.photoComparison} onChange={(v) => set({ photoComparison: v })} label="Allow side-by-side photo comparison" />
        <Toggle checked={st.showStreaks} onChange={(v) => set({ showStreaks: v })} label="Show consistency counts" hint="Off by default. No streak is ever ‘lost’; rest days count." />
        <Toggle checked={st.mediaConsent} onChange={(v) => set({ mediaConsent: v })} label="Allow private photos on this device" />
        <Toggle checked={st.audioConsent} onChange={(v) => set({ audioConsent: v })} label="Allow private voice recordings on this device" />
      </div>

      <SectionTitle title="Learning" />
      <div className="card stack">
        <Toggle checked={st.showTranslit} onChange={(v) => set({ showTranslit: v })} label="Show transliteration / pinyin" />
        <Toggle checked={st.ignoreDiacritics} onChange={(v) => set({ ignoreDiacritics: v })} label="Ignore accents, tone marks and Arabic vowel marks when checking typed answers" />
        <Toggle checked={st.trackFillers} onChange={(v) => set({ trackFillers: v })} label="Count chosen filler phrases in typed English transcripts" hint="A simple text heuristic you can use if it helps; not a score." />
        {st.trackFillers && (
          <Field label="Phrases to watch (comma separated)">
            <input type="text" value={fillers} onChange={(e) => setFillers(e.target.value)} onBlur={() => set({ fillerPhrases: fillers.split(',').map((x) => x.trim()).filter(Boolean) })} />
          </Field>
        )}
      </div>

      <SectionTitle title="Data & backup" />
      <div className="card stack-sm">
        <p className="muted" style={{ margin: 0 }}>Last backup: {st.lastBackupAt ? formatHuman(st.lastBackupAt.slice(0, 10), { year: true }) : 'never'}</p>
        <Field label="Backup reminder (days, 0 = off)">
          <input type="number" min={0} max={60} value={st.backupReminderDays} onChange={(e) => set({ backupReminderDays: Math.max(0, Number(e.target.value) || 0) })} />
        </Field>
        <a className="btn" href="#/settings/data">Backup, restore, export & delete</a>
      </div>

      <SectionTitle title="Install on Android" />
      <div className="card stack-sm">
        <ol style={{ margin: 0, paddingLeft: 18 }}>
          <li>Open the site in Chrome on your phone.</li>
          <li>Tap the ⋮ menu → <strong>Install app</strong> (or <strong>Add to Home screen</strong>).</li>
          <li>Open it from the home-screen icon. After the first load it works offline.</li>
        </ol>
        <small className="faint">On other browsers the app works normally in a tab. Data is tied to this exact site address — back up before switching to a different address (for example a custom domain).</small>
      </div>
      <small className="faint">PROJECT 121 · offline-first · no accounts, analytics or AI services.</small>
    </div>
  );
}
