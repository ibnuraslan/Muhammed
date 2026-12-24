/**
 * Local JSON backup / restore. Backups are files the user downloads; nothing
 * is uploaded. Media is excluded unless explicitly chosen. Restore validates
 * the whole file first and applies changes in a single transaction, so a
 * corrupt file never overwrites existing data.
 */

import type { WriteOp } from './db';
import { COLLECTIONS, SCHEMA_VERSION, SINGLETON_KEYS, type CollectionName, type MediaMeta } from './schema';
import type { AppState } from './store';
import { fromBase64, toBase64 } from '../domain/crypto';

export interface BackupFile {
  format: 'p121-backup';
  schemaVersion: number;
  exportedAt: string;
  includesMedia: boolean;
  counts: Record<string, number>;
  dateSpan: { from: string | null; to: string | null };
  kv: Record<string, unknown>;
  collections: Record<string, unknown[]>;
  media?: { id: string; mime: string; data: string }[];
}

export function dateSpanOf(collections: Record<string, unknown[]>): { from: string | null; to: string | null } {
  let from: string | null = null, to: string | null = null;
  for (const recs of Object.values(collections)) {
    for (const r of recs as { date?: unknown }[]) {
      if (typeof r?.date === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(r.date)) {
        if (!from || r.date < from) from = r.date;
        if (!to || r.date > to) to = r.date;
      }
    }
  }
  return { from, to };
}

export async function buildBackup(
  state: AppState,
  opts: { includeMedia: boolean; getBlob?: (id: string) => Promise<Blob | null>; nowIso: string },
): Promise<BackupFile> {
  const collections: Record<string, unknown[]> = {};
  const counts: Record<string, number> = {};
  for (const c of COLLECTIONS) {
    let recs = Object.values(state.col[c]) as unknown[];
    if (c === 'media' && !opts.includeMedia) recs = [];
    collections[c] = recs;
    counts[c] = recs.length;
  }
  const kv: Record<string, unknown> = {};
  for (const k of SINGLETON_KEYS) kv[k] = state.kv[k];
  const file: BackupFile = {
    format: 'p121-backup',
    schemaVersion: SCHEMA_VERSION,
    exportedAt: opts.nowIso,
    includesMedia: opts.includeMedia,
    counts,
    dateSpan: dateSpanOf(collections),
    kv,
    collections,
  };
  if (opts.includeMedia && opts.getBlob) {
    file.media = [];
    for (const m of Object.values(state.col.media) as MediaMeta[]) {
      const blob = await opts.getBlob(m.id);
      if (blob) file.media.push({ id: m.id, mime: m.mime, data: toBase64(new Uint8Array(await blob.arrayBuffer())) });
    }
  }
  return file;
}

export interface BackupPreview {
  ok: boolean;
  errors: string[];
  counts: Record<string, number>;
  dateSpan: { from: string | null; to: string | null };
  exportedAt: string | null;
  includesMedia: boolean;
}

export function validateBackup(raw: unknown): BackupPreview {
  const errors: string[] = [];
  const fail = (e: string): BackupPreview => ({ ok: false, errors: [e], counts: {}, dateSpan: { from: null, to: null }, exportedAt: null, includesMedia: false });
  if (!raw || typeof raw !== 'object') return fail('This file is not a PROJECT 121 backup.');
  const b = raw as Partial<BackupFile>;
  if (b.format !== 'p121-backup') return fail('This file is not a PROJECT 121 backup (missing format marker).');
  if (typeof b.schemaVersion !== 'number') return fail('Backup has no schema version.');
  if (b.schemaVersion > SCHEMA_VERSION) return fail(`Backup was made by a newer version (schema ${b.schemaVersion}). Update the app first.`);
  if (!b.collections || typeof b.collections !== 'object') return fail('Backup has no data section.');
  if (!b.kv || typeof b.kv !== 'object') return fail('Backup has no settings section.');
  const counts: Record<string, number> = {};
  for (const [name, recs] of Object.entries(b.collections)) {
    if (!(COLLECTIONS as string[]).includes(name)) {
      errors.push(`Unknown section "${name}".`);
      continue;
    }
    if (!Array.isArray(recs)) {
      errors.push(`Section "${name}" is not a list.`);
      continue;
    }
    const ids = new Set<string>();
    recs.forEach((r, i) => {
      const id = (r as { id?: unknown })?.id;
      if (typeof id !== 'string' || !id) errors.push(`${name}[${i}] has no id.`);
      else if (ids.has(id)) errors.push(`${name} contains duplicate id ${id}.`);
      else ids.add(id);
    });
    counts[name] = recs.length;
  }
  if (b.media !== undefined) {
    if (!Array.isArray(b.media)) errors.push('Media section is invalid.');
    else b.media.forEach((m, i) => {
      if (typeof m?.id !== 'string' || typeof m?.data !== 'string') errors.push(`media[${i}] is invalid.`);
    });
  }
  if (errors.length > 20) errors.splice(20, errors.length - 20, '…and more problems.');
  return {
    ok: errors.length === 0,
    errors,
    counts,
    dateSpan: b.dateSpan ?? dateSpanOf(b.collections as Record<string, unknown[]>),
    exportedAt: b.exportedAt ?? null,
    includesMedia: !!b.media?.length,
  };
}

function updatedAt(r: unknown): string {
  const o = r as { updatedAt?: string; completedAt?: string; at?: string; createdAt?: string };
  return o?.updatedAt ?? o?.completedAt ?? o?.at ?? o?.createdAt ?? '';
}

/**
 * Build the write operations for a restore.
 * - replace: clear every collection, then write the backup.
 * - merge: add records that don't exist; for conflicts, keep whichever has the
 *   newer updatedAt (ties keep the existing record). Settings are kept unless
 *   the device has none.
 */
export function planRestore(current: AppState, b: BackupFile, mode: 'merge' | 'replace'): { ops: WriteOp[]; added: number; updated: number; kept: number } {
  const ops: WriteOp[] = [];
  let added = 0, updated = 0, kept = 0;
  if (mode === 'replace') {
    for (const c of COLLECTIONS) ops.push({ kind: 'clear', store: c });
    ops.push({ kind: 'clear', store: 'kv' });
    if (b.media?.length) ops.push({ kind: 'clear', store: 'blobs' });
    for (const k of SINGLETON_KEYS) if (b.kv[k] !== undefined) ops.push({ kind: 'kv', store: 'kv', key: k, value: b.kv[k] });
    for (const [name, recs] of Object.entries(b.collections)) {
      for (const r of recs) {
        ops.push({ kind: 'put', store: name, value: r });
        added++;
      }
    }
  } else {
    for (const k of SINGLETON_KEYS) {
      if (b.kv[k] !== undefined && current.kv[k] === undefined) ops.push({ kind: 'kv', store: 'kv', key: k, value: b.kv[k] });
    }
    for (const [name, recs] of Object.entries(b.collections)) {
      const existing = current.col[name as CollectionName] as Record<string, unknown>;
      for (const r of recs) {
        const id = (r as { id: string }).id;
        const cur = existing[id];
        if (!cur) {
          ops.push({ kind: 'put', store: name, value: r });
          added++;
        } else if (updatedAt(r) > updatedAt(cur)) {
          ops.push({ kind: 'put', store: name, value: r });
          updated++;
        } else kept++;
      }
    }
  }
  for (const m of b.media ?? []) {
    const bytes = fromBase64(m.data);
    ops.push({ kind: 'put', store: 'blobs', value: { id: m.id, blob: new Blob([bytes], { type: m.mime }) } });
  }
  return { ops, added, updated, kept };
}

/* ------------------------------- CSV ----------------------------------- */

export function toCsv(rows: (string | number | null | undefined)[][]): string {
  return rows
    .map((r) =>
      r
        .map((v) => {
          const s = v === null || v === undefined ? '' : String(v);
          const safe = /^[=+\-@]/.test(s) ? `'${s}` : s; // avoid spreadsheet formula injection
          return /[",\n\r]/.test(safe) ? `"${safe.replace(/"/g, '""')}"` : safe;
        })
        .join(','),
    )
    .join('\r\n');
}
