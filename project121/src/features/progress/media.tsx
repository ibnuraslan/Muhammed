import { useEffect, useState } from 'react';
import { toast } from '../../components/Toast';
import { Icon, downloadFile } from '../../components/ui';
import { getBlob, putBlob, writeBatch } from '../../storage/db';
import type { MediaMeta } from '../../storage/schema';
import { nowIso, store, uid } from '../../storage/store';

/** Object URL for a stored blob; revoked on unmount. */
export function useBlobUrl(id: string | null): string | null {
  const [url, setUrl] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    let u: string | null = null;
    if (id) {
      getBlob(id)
        .then((b) => {
          if (b && alive) {
            u = URL.createObjectURL(b);
            setUrl(u);
          }
        })
        .catch(() => setUrl(null));
    }
    return () => {
      alive = false;
      if (u) URL.revokeObjectURL(u);
      setUrl(null);
    };
  }, [id]);
  return url;
}

export async function deleteMedia(meta: MediaMeta): Promise<void> {
  await writeBatch([
    { kind: 'delete', store: 'blobs', key: meta.id },
    { kind: 'delete', store: 'media', key: meta.id },
  ]);
  await store.remove('media', [meta.id]);
  toast('Deleted from this device');
}

export async function exportMedia(meta: MediaMeta): Promise<void> {
  const b = await getBlob(meta.id);
  if (!b) return toast('File not found', { kind: 'error' });
  const ext = meta.mime.split('/')[1]?.split(';')[0] ?? 'bin';
  downloadFile(`${meta.label || meta.kind}-${meta.date}.${ext}`, b, meta.mime);
}

export function MediaPlayer({ meta }: { meta: MediaMeta }) {
  const url = useBlobUrl(meta.id);
  return (
    <div className="row wrap card tight">
      {url ? <audio controls src={url} preload="metadata" style={{ flex: '1 1 200px' }} aria-label={`Recording ${meta.date}`} /> : <span className="muted">Loading…</span>}
      <small className="faint">
        {meta.date} · {meta.durationSec ?? '?'}s
      </small>
      <button type="button" className="icon-btn" aria-label="Export recording" onClick={() => void exportMedia(meta)}>
        ⤓
      </button>
      <button type="button" className="icon-btn" aria-label="Delete recording" onClick={() => void deleteMedia(meta)}>
        <Icon name="trash" size={18} />
      </button>
    </div>
  );
}

/**
 * Resize an image on-device (keeps EXIF orientation via createImageBitmap's
 * 'from-image'), returning a JPEG blob. Original is kept when keepOriginal.
 */
export async function prepareImage(file: File, keepOriginal: boolean, maxSide = 1600): Promise<{ blob: Blob; width: number | null; height: number | null }> {
  if (keepOriginal || typeof createImageBitmap === 'undefined') return { blob: file, width: null, height: null };
  try {
    const bmp = await createImageBitmap(file, { imageOrientation: 'from-image' });
    const scale = Math.min(1, maxSide / Math.max(bmp.width, bmp.height));
    const w = Math.round(bmp.width * scale), h = Math.round(bmp.height * scale);
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    canvas.getContext('2d')!.drawImage(bmp, 0, 0, w, h);
    bmp.close();
    const blob = await new Promise<Blob | null>((res) => canvas.toBlob(res, 'image/jpeg', 0.88));
    return blob ? { blob, width: w, height: h } : { blob: file, width: bmp.width, height: bmp.height };
  } catch {
    return { blob: file, width: null, height: null };
  }
}

export async function saveImage(file: File, opts: { kind: 'reference' | 'progress'; slot: string | null; label: string; date: string; keepOriginal: boolean; replace?: MediaMeta }): Promise<void> {
  if (!file.type.startsWith('image/')) {
    toast('Please choose an image file.', { kind: 'error' });
    return;
  }
  const { blob, width, height } = await prepareImage(file, opts.keepOriginal);
  const id = uid('img');
  try {
    await putBlob(id, blob);
    await store.put('media', { id, kind: opts.kind, slot: opts.slot, mime: blob.type || file.type, size: blob.size, width, height, durationSec: null, date: opts.date, label: opts.label, lessonId: null, createdAt: nowIso(), updatedAt: nowIso() });
    if (opts.replace) await deleteMedia(opts.replace);
    toast('Saved privately on this device');
  } catch (err) {
    toast(`Could not save image: ${(err as Error).message}`, { kind: 'error' });
  }
}
