import { useEffect, useRef, useState } from 'react';
import { putBlob } from '../../storage/db';
import { nowIso, store, uid, useAppState } from '../../storage/store';
import { MediaPlayer } from '../progress/media';
import { todayIn } from '../../domain/date';
import { toast } from '../../components/Toast';

/**
 * Optional private recording. Microphone is requested only after the user
 * presses Record (and has given audio consent). Audio stays in IndexedDB on
 * this device; nothing is uploaded or transcribed.
 */
export function Recorder({ lessonId, label }: { lessonId: string; label: string }) {
  const s = useAppState();
  const supported = typeof window !== 'undefined' && !!navigator.mediaDevices?.getUserMedia && typeof MediaRecorder !== 'undefined';
  const [state, setState] = useState<'idle' | 'recording' | 'denied' | 'error'>('idle');
  const [secs, setSecs] = useState(0);
  const recRef = useRef<MediaRecorder | null>(null);
  const chunks = useRef<Blob[]>([]);
  const startedAt = useRef(0);
  const consent = s.kv.settings.audioConsent;
  const recordings = Object.values(s.col.media).filter((m) => m.kind === 'recording' && m.lessonId === lessonId).sort((a, b) => b.createdAt.localeCompare(a.createdAt));

  useEffect(() => {
    if (state !== 'recording') return;
    const t = setInterval(() => setSecs(Math.round((Date.now() - startedAt.current) / 1000)), 500);
    return () => clearInterval(t);
  }, [state]);

  useEffect(() => () => recRef.current?.stream.getTracks().forEach((t) => t.stop()), []);

  if (!supported) return <p className="faint">Recording isn’t supported in this browser. Use the timer and write notes instead.</p>;
  if (!consent) {
    return (
      <div className="card tight stack-sm">
        <small className="muted">Optional: record yourself privately to compare later. Recordings stay on this phone only and are not included in backups unless you choose.</small>
        <button type="button" className="btn small" onClick={() => void store.setKV('settings', { ...s.kv.settings, audioConsent: true })}>
          Allow private recordings
        </button>
      </div>
    );
  }

  const start = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      chunks.current = [];
      rec.ondataavailable = (e) => e.data.size && chunks.current.push(e.data);
      rec.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunks.current, { type: rec.mimeType || 'audio/webm' });
        const id = uid('rec');
        try {
          await putBlob(id, blob);
          await store.put('media', {
            id, kind: 'recording', slot: null, mime: blob.type, size: blob.size, width: null, height: null,
            durationSec: Math.round((Date.now() - startedAt.current) / 1000), date: todayIn(s.kv.programme.timezone), label, lessonId,
            createdAt: nowIso(), updatedAt: nowIso(),
          });
          toast('Recording saved on this device');
        } catch (err) {
          toast(`Could not save recording: ${(err as Error).message}`, { kind: 'error' });
        }
      };
      recRef.current = rec;
      startedAt.current = Date.now();
      setSecs(0);
      rec.start();
      setState('recording');
    } catch (err) {
      setState((err as DOMException)?.name === 'NotAllowedError' ? 'denied' : 'error');
    }
  };

  const stop = () => {
    recRef.current?.stop();
    setState('idle');
  };

  return (
    <div className="stack-sm">
      {state === 'denied' && <div className="banner warn">Microphone permission was denied. You can still practise with the timer and notes, or allow the microphone in your browser’s site settings.</div>}
      {state === 'error' && <div className="banner warn">The microphone couldn’t start. Use the timer and notes instead.</div>}
      {state === 'recording' ? (
        <button type="button" className="btn danger" onClick={stop}>
          ■ Stop recording ({secs}s)
        </button>
      ) : (
        <button type="button" className="btn" onClick={() => void start()}>
          ● Record privately
        </button>
      )}
      {recordings.map((r) => (
        <MediaPlayer key={r.id} meta={r} />
      ))}
    </div>
  );
}
