import 'fake-indexeddb/auto';
import { beforeEach, describe, expect, it } from 'vitest';
import { buildBackup, planRestore, toCsv, validateBackup } from '../src/storage/backup';
import { deleteDatabase, resetDbHandle } from '../src/storage/db';
import { Store } from '../src/storage/store';
import type { TaskOccurrence } from '../src/domain/tasks';

const occ = (id: string, updatedAt: string, status: TaskOccurrence['status'] = 'done'): TaskOccurrence => ({ id, templateId: id.split('@')[0], date: id.split('@')[1], status, completedAt: status === 'done' ? updatedAt : null, planned: true, updatedAt });

describe('IndexedDB store', () => {
  beforeEach(async () => {
    await deleteDatabase();
    resetDbHandle();
  });

  it('persists across a "browser restart" and seeds four channels once', async () => {
    const a = new Store();
    await a.load();
    expect(Object.keys(a.getState().col.channels)).toHaveLength(4);
    await a.put('occurrences', occ('t1@2026-12-25', '2026-12-25T10:00:00Z'));
    await a.setKV('settings', { ...a.getState().kv.settings, appName: 'Renamed' });
    resetDbHandle();
    const b = new Store();
    await b.load();
    expect(b.getState().col.occurrences['t1@2026-12-25'].status).toBe('done');
    expect(b.getState().kv.settings.appName).toBe('Renamed');
    expect(Object.keys(b.getState().col.channels)).toHaveLength(4); // not duplicated
  });

  it('backup → validate → restore (replace and merge) without duplicates', async () => {
    const a = new Store();
    await a.load();
    await a.put('occurrences', occ('t1@2026-12-25', '2026-12-25T10:00:00Z'));
    const file = await buildBackup(a.getState(), { includeMedia: false, nowIso: '2026-12-26T00:00:00Z' });
    expect(file.includesMedia).toBe(false);
    expect(file.collections.media).toEqual([]);
    const roundTrip = JSON.parse(JSON.stringify(file));
    const prev = validateBackup(roundTrip);
    expect(prev.ok).toBe(true);
    expect(prev.dateSpan).toEqual({ from: '2026-12-25', to: '2026-12-25' });

    // Local edit newer than backup survives merge; older one is replaced.
    await a.put('occurrences', occ('t1@2026-12-25', '2026-12-27T10:00:00Z', 'open'));
    await a.put('occurrences', occ('t2@2026-12-26', '2026-12-26T10:00:00Z'));
    const merged = planRestore(a.getState(), roundTrip, 'merge');
    expect(merged.added).toBe(0);
    expect(merged.kept).toBeGreaterThan(0);
    await a.applyBatch(merged.ops);
    expect(a.getState().col.occurrences['t1@2026-12-25'].status).toBe('open');
    expect(a.getState().col.occurrences['t2@2026-12-26']).toBeTruthy();

    const replaced = planRestore(a.getState(), roundTrip, 'replace');
    await a.applyBatch(replaced.ops);
    expect(a.getState().col.occurrences['t1@2026-12-25'].status).toBe('done');
    expect(a.getState().col.occurrences['t2@2026-12-26']).toBeUndefined();
    expect(Object.keys(a.getState().col.channels)).toHaveLength(4);
  });

  it('rejects corrupt or foreign files without touching data', async () => {
    expect(validateBackup(null).ok).toBe(false);
    expect(validateBackup({ hello: 1 }).ok).toBe(false);
    expect(validateBackup({ format: 'p121-backup', schemaVersion: 99, kv: {}, collections: {} }).errors[0]).toMatch(/newer version/);
    const dup = validateBackup({ format: 'p121-backup', schemaVersion: 1, kv: {}, collections: { tasks: [{ id: 'a' }, { id: 'a' }] } });
    expect(dup.ok).toBe(false);
    expect(validateBackup({ format: 'p121-backup', schemaVersion: 1, kv: {}, collections: { tasks: [{ title: 'no id' }] } }).ok).toBe(false);
  });
});

describe('csv', () => {
  it('escapes and defuses formulas', () => {
    expect(toCsv([['a,b', '=SUM(1)', 'x"y', null]])).toBe('"a,b",\'=SUM(1),"x""y",');
  });
});
