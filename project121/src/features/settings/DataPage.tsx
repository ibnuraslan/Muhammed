import { useEffect, useRef, useState } from 'react';
import { exerciseById, lessonById } from '../../app/content';
import { toast } from '../../components/Toast';
import { BackLink, Confirm, Field, SectionTitle, Toggle, downloadFile } from '../../components/ui';
import { decryptText, encryptText, isEncryptedEnvelope } from '../../domain/crypto';
import { todayIn } from '../../domain/date';
import { buildBackup, planRestore, toCsv, validateBackup, type BackupFile, type BackupPreview } from '../../storage/backup';
import { deleteDatabase, getBlob, requestPersistence, storageEstimate } from '../../storage/db';
import { nowIso, store, useAppState } from '../../storage/store';

export default function DataPage() {
  const s = useAppState();
  const [includeMedia, setIncludeMedia] = useState(false);
  const [encrypt, setEncrypt] = useState(false);
  const [pw, setPw] = useState('');
  const [pending, setPending] = useState<{ file: BackupFile; preview: BackupPreview } | null>(null);
  const [needPw, setNeedPw] = useState<unknown>(null);
  const [restorePw, setRestorePw] = useState('');
  const [mode, setMode] = useState<'merge' | 'replace'>('merge');
  const [confirmRestore, setConfirmRestore] = useState(false);
  const [confirmWipe, setConfirmWipe] = useState(false);
  const [est, setEst] = useState<{ usage: number; quota: number } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const today = todayIn(s.kv.programme.timezone);

  useEffect(() => {
    void storageEstimate().then(setEst);
  }, [s.col.media]);

  const doExport = async () => {
    try {
      const file = await buildBackup(s, { includeMedia, getBlob, nowIso: nowIso() });
      const json = JSON.stringify(file);
      if (encrypt) {
        const env = await encryptText(json, pw);
        downloadFile(`project121-backup-${today}.encrypted.json`, JSON.stringify(env), 'application/json');
      } else {
        downloadFile(`project121-backup-${today}.json`, json, 'application/json');
      }
      await store.setKV('settings', { ...s.kv.settings, lastBackupAt: nowIso() });
      toast('Backup downloaded. Keep it somewhere safe (it contains your private data).');
    } catch (e) {
      toast(`Backup failed: ${(e as Error).message}`, { kind: 'error' });
    }
  };

  const readFile = async (f: File) => {
    setError(null);
    setPending(null);
    let raw: unknown;
    try {
      raw = JSON.parse(await f.text());
    } catch {
      setError('This file is not valid JSON. Nothing was changed.');
      return;
    }
    if (isEncryptedEnvelope(raw)) {
      setNeedPw(raw);
      return;
    }
    checkRaw(raw);
  };

  const checkRaw = (raw: unknown) => {
    const preview = validateBackup(raw);
    if (!preview.ok) {
      setError(`Backup rejected — nothing was changed. ${preview.errors.join(' ')}`);
      return;
    }
    setPending({ file: raw as BackupFile, preview });
  };

  const decrypt = async () => {
    try {
      const txt = await decryptText(needPw as never, restorePw);
      setNeedPw(null);
      setRestorePw('');
      checkRaw(JSON.parse(txt));
    } catch (e) {
      setError((e as Error).message);
    }
  };

  const restore = async () => {
    if (!pending) return;
    try {
      const { ops, added, updated, kept } = planRestore(s, pending.file, mode);
      await store.applyBatch(ops);
      toast(mode === 'replace' ? `Restored ${added} records (replaced device data)` : `Merged: ${added} added, ${updated} updated, ${kept} kept`);
      setPending(null);
    } catch (e) {
      setError(`Restore failed and was rolled back — your data is unchanged. ${(e as Error).message}`);
    }
    setConfirmRestore(false);
  };

  const csv = (name: string, rows: (string | number | null | undefined)[][]) => downloadFile(`project121-${name}-${today}.csv`, toCsv(rows), 'text/csv');
  const sessions = Object.values(s.col.sessions);
  const exportWorkouts = () => csv('workouts', [['date', 'session', 'option', 'exercise', 'planned_exercise', 'set', 'side', 'value', 'unit', 'load', 'rir', 'skipped', 'note'], ...sessions.flatMap((x) => x.exercises.flatMap((e) => e.sets.map((st) => [x.date, x.title, x.option, exerciseById(e.exerciseId)?.name ?? e.exerciseId, e.plannedExerciseId, st.setIndex + 1, st.side, st.value, exerciseById(e.exerciseId)?.measure === 'time' ? 's' : 'reps', st.load, st.rir, st.skipped ? 'yes' : '', st.note]))) ]);
  const exportTasks = () => csv('tasks', [['title', 'category', 'priority', 'recurrence', 'duration_min', 'deleted'], ...Object.values(s.col.tasks).map((t) => [t.title, t.category, t.priority, JSON.stringify(t.recurrence), t.durationMin, t.deletedAt ? 'yes' : '']), [], ['occurrence', 'status', 'completed_at', 'skip_reason'], ...Object.values(s.col.occurrences).map((o) => [o.id, o.status, o.completedAt, o.skipReason])]);
  const exportStudy = () => csv('study', [['date', 'track', 'lesson', 'title', 'minutes', 'correct', 'total', 'confidence'], ...Object.values(s.col.attempts).map((a) => [a.date, a.track, a.lessonId, lessonById(a.lessonId)?.title, a.minutes, a.correct, a.total, a.confidence])]);
  const exportMeasurements = () => csv('measurements', [['date', 'kind', 'value', 'unit', 'method', 'time_of_day', 'note'], ...Object.values(s.col.measurements).map((m) => [m.date, m.kind, m.value, m.unit, m.method, m.timeOfDay, m.note])]);

  const wipe = async () => {
    await deleteDatabase();
    try { localStorage.removeItem('p121-theme'); } catch { /* ignore */ }
    location.reload();
  };

  const mediaCount = Object.keys(s.col.media).length;
  return (
    <div className="stack">
      <BackLink href="#/settings" label="Settings" />
      <h1>Data</h1>
      <div className="banner info">
        <span className="grow">Everything is stored in this browser for this site address only. Browser storage is not encrypted and can be cleared by the browser or phone. Moving to a new address (e.g. a custom domain) needs a backup and restore. There is no cloud sync.</span>
      </div>
      {est && (
        <small className="muted">
          Using about {(est.usage / 1048576).toFixed(1)} MB of {(est.quota / 1048576).toFixed(0)} MB available.{' '}
          <button type="button" className="btn ghost small" onClick={() => void requestPersistence().then((r) => toast(r ? 'Browser agreed to keep data persistently' : r === false ? 'Browser declined persistent storage; keep regular backups' : 'Not supported in this browser'))}>
            Ask browser to keep data
          </button>
        </small>
      )}

      <SectionTitle title="Back up" />
      <div className="card stack">
        <Toggle checked={includeMedia} onChange={setIncludeMedia} label={`Include photos & recordings (${mediaCount})`} hint="Off by default — backups then contain no images or audio." />
        <Toggle checked={encrypt} onChange={setEncrypt} label="Encrypt with a password" hint="AES-GCM via your browser’s Web Crypto. If you forget the password, the backup can’t be opened." />
        {encrypt && (
          <Field label="Password (8+ characters)" error={pw && pw.length < 8 ? 'Too short' : null}>
            <input type="password" autoComplete="new-password" value={pw} onChange={(e) => setPw(e.target.value)} />
          </Field>
        )}
        {!encrypt && <small className="muted">Unencrypted backups are readable by anyone who gets the file.</small>}
        <button type="button" className="btn primary" disabled={encrypt && pw.length < 8} onClick={() => void doExport()}>Download backup</button>
      </div>

      <SectionTitle title="Restore" />
      <div className="card stack">
        <input ref={fileRef} type="file" accept="application/json,.json" hidden onChange={(e) => { const f = e.target.files?.[0]; if (f) void readFile(f); e.target.value = ''; }} />
        <button type="button" className="btn" onClick={() => fileRef.current?.click()}>Choose backup file…</button>
        {error && <div className="banner danger" role="alert">{error}</div>}
        {needPw !== null && (
          <div className="stack-sm">
            <Field label="This backup is encrypted — enter its password">
              <input type="password" autoComplete="current-password" value={restorePw} onChange={(e) => setRestorePw(e.target.value)} />
            </Field>
            <button type="button" className="btn small" onClick={() => void decrypt()}>Unlock</button>
          </div>
        )}
        {pending && (
          <div className="card tight stack-sm">
            <strong>Backup preview</strong>
            <small className="muted">Exported {pending.preview.exportedAt?.slice(0, 10) ?? 'unknown'} · dates {pending.preview.dateSpan.from ?? '—'} → {pending.preview.dateSpan.to ?? '—'} · media {pending.preview.includesMedia ? 'included' : 'not included'}</small>
            <div className="table-scroll">
              <table className="data">
                <tbody>
                  {Object.entries(pending.preview.counts).filter(([, n]) => n > 0).map(([k, n]) => (
                    <tr key={k}><td>{k}</td><td>{n} in backup</td><td>{Object.keys(s.col[k as keyof typeof s.col] ?? {}).length} on device</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
            <Field label="How to restore">
              <select value={mode} onChange={(e) => setMode(e.target.value as 'merge' | 'replace')}>
                <option value="merge">Merge (keep device data; add missing; newer edits win)</option>
                <option value="replace">Replace everything on this device</option>
              </select>
            </Field>
            <button type="button" className={mode === 'replace' ? 'btn danger' : 'btn primary'} onClick={() => setConfirmRestore(true)}>Restore…</button>
          </div>
        )}
      </div>

      <SectionTitle title="Export as CSV" />
      <div className="card row wrap">
        <button type="button" className="btn small" onClick={exportWorkouts}>Workouts</button>
        <button type="button" className="btn small" onClick={exportTasks}>Tasks</button>
        <button type="button" className="btn small" onClick={exportStudy}>Study</button>
        <button type="button" className="btn small" onClick={exportMeasurements}>Measurements</button>
      </div>

      <SectionTitle title="Delete" />
      <div className="card stack-sm">
        <p className="muted" style={{ margin: 0 }}>Delete individual photos and recordings from the reference board and lessons. To remove everything on this device:</p>
        <button type="button" className="btn danger" onClick={() => setConfirmWipe(true)}>Delete all local data…</button>
      </div>

      {confirmRestore && pending && (
        <Confirm
          title={mode === 'replace' ? 'Replace all data?' : 'Merge backup?'}
          danger={mode === 'replace'}
          body={<p>{mode === 'replace' ? 'All data currently on this device will be replaced by the backup. Consider downloading a backup of the current data first.' : 'Records missing on this device are added; for the same record, the more recently edited version is kept.'}</p>}
          confirmLabel={mode === 'replace' ? 'Replace' : 'Merge'}
          requireText={mode === 'replace' ? 'REPLACE' : undefined}
          onCancel={() => setConfirmRestore(false)}
          onConfirm={() => void restore()}
        />
      )}
      {confirmWipe && (
        <Confirm
          title="Delete everything?"
          danger
          body={<p>This permanently deletes all tasks, logs, settings, photos and recordings stored by this app on this device. Download a backup first if you might want them.</p>}
          confirmLabel="Delete all data"
          requireText="DELETE"
          onCancel={() => setConfirmWipe(false)}
          onConfirm={() => void wipe()}
        />
      )}
    </div>
  );
}
