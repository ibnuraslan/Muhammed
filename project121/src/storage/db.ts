/**
 * Thin promise wrapper over IndexedDB. One database per origin:
 *   kv          — singleton documents (settings, profile, …), out-of-line keys
 *   <collection> — one object store per collection, keyPath 'id'
 *   blobs       — media blobs { id, blob }, loaded lazily (never kept in memory)
 */

import { COLLECTIONS, SCHEMA_VERSION, type CollectionName } from './schema';

export const DB_NAME = 'project121';

export class StorageError extends Error {
  constructor(message: string, public readonly cause?: unknown) {
    super(message);
  }
}

function describe(err: unknown): string {
  const name = (err as DOMException)?.name;
  if (name === 'QuotaExceededError') return 'Device storage is full. Export a backup and delete large photos or recordings to free space.';
  if (name === 'InvalidStateError') return 'Storage is unavailable (private browsing may block it).';
  return `Storage error: ${(err as Error)?.message ?? String(err)}`;
}

let dbPromise: Promise<IDBDatabase> | null = null;

/** Ordered migrations: index i upgrades from version i to i+1. */
const MIGRATIONS: ((db: IDBDatabase, tx: IDBTransaction) => void)[] = [
  (db) => {
    db.createObjectStore('kv');
    db.createObjectStore('blobs', { keyPath: 'id' });
    for (const c of COLLECTIONS) {
      const os = db.createObjectStore(c, { keyPath: 'id' });
      if (['occurrences', 'sessions', 'readiness', 'attempts', 'foodLogs', 'measurements', 'activity', 'sleep'].includes(c)) {
        os.createIndex('date', 'date');
      }
    }
  },
];

export function openDb(idb: IDBFactory = globalThis.indexedDB): Promise<IDBDatabase> {
  if (dbPromise) return dbPromise;
  dbPromise = new Promise((resolve, reject) => {
    if (!idb) {
      reject(new StorageError('This browser does not support IndexedDB, so data cannot be saved on this device.'));
      return;
    }
    const req = idb.open(DB_NAME, SCHEMA_VERSION);
    req.onupgradeneeded = (ev) => {
      const db = req.result;
      const tx = req.transaction!;
      for (let v = ev.oldVersion; v < SCHEMA_VERSION; v++) MIGRATIONS[v](db, tx);
    };
    req.onsuccess = () => {
      const db = req.result;
      db.onversionchange = () => {
        db.close();
        dbPromise = null;
      };
      resolve(db);
    };
    req.onerror = () => reject(new StorageError(describe(req.error), req.error));
    req.onblocked = () => reject(new StorageError('Storage upgrade blocked: close other tabs of this app and reload.'));
  });
  dbPromise.catch(() => {
    dbPromise = null;
  });
  return dbPromise;
}

export function resetDbHandle(): void {
  dbPromise = null;
}

function txDone(tx: IDBTransaction): Promise<void> {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(new StorageError(describe(tx.error), tx.error));
    tx.onabort = () => reject(new StorageError(describe(tx.error), tx.error));
  });
}

function reqP<T>(r: IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(new StorageError(describe(r.error), r.error));
  });
}

export async function loadAll(): Promise<{ kv: Record<string, unknown>; collections: Record<CollectionName, unknown[]> }> {
  const db = await openDb();
  const tx = db.transaction(['kv', ...COLLECTIONS], 'readonly');
  const kvStore = tx.objectStore('kv');
  const keys = await reqP(kvStore.getAllKeys());
  const vals = await reqP(kvStore.getAll());
  const kv: Record<string, unknown> = {};
  keys.forEach((k, i) => (kv[String(k)] = vals[i]));
  const collections = {} as Record<CollectionName, unknown[]>;
  for (const c of COLLECTIONS) collections[c] = await reqP(tx.objectStore(c).getAll());
  await txDone(tx);
  return { kv, collections };
}

export interface WriteOp {
  kind: 'put' | 'delete' | 'kv' | 'clear';
  store: string;
  key?: string;
  value?: unknown;
}

/** Apply a batch atomically (one transaction): all succeed or none. */
export async function writeBatch(ops: WriteOp[]): Promise<void> {
  if (!ops.length) return;
  const db = await openDb();
  const stores = [...new Set(ops.map((o) => o.store))];
  const tx = db.transaction(stores, 'readwrite');
  for (const op of ops) {
    const os = tx.objectStore(op.store);
    if (op.kind === 'put') os.put(op.value);
    else if (op.kind === 'kv') os.put(op.value, op.key);
    else if (op.kind === 'delete') os.delete(op.key!);
    else if (op.kind === 'clear') os.clear();
  }
  await txDone(tx);
}

export async function putBlob(id: string, blob: Blob): Promise<void> {
  await writeBatch([{ kind: 'put', store: 'blobs', value: { id, blob } }]);
}

export async function getBlob(id: string): Promise<Blob | null> {
  const db = await openDb();
  const tx = db.transaction('blobs', 'readonly');
  const rec = (await reqP(tx.objectStore('blobs').get(id))) as { id: string; blob: Blob } | undefined;
  return rec?.blob ?? null;
}

export async function allBlobIds(): Promise<string[]> {
  const db = await openDb();
  const tx = db.transaction('blobs', 'readonly');
  return (await reqP(tx.objectStore('blobs').getAllKeys())).map(String);
}

export async function deleteDatabase(idb: IDBFactory = globalThis.indexedDB): Promise<void> {
  const db = await dbPromise?.catch(() => null);
  db?.close();
  dbPromise = null;
  await new Promise<void>((resolve, reject) => {
    const r = idb.deleteDatabase(DB_NAME);
    r.onsuccess = () => resolve();
    r.onerror = () => reject(new StorageError(describe(r.error)));
    r.onblocked = () => resolve();
  });
}

export async function storageEstimate(): Promise<{ usage: number; quota: number } | null> {
  try {
    const est = await navigator.storage?.estimate?.();
    if (!est) return null;
    return { usage: est.usage ?? 0, quota: est.quota ?? 0 };
  } catch {
    return null;
  }
}

export async function requestPersistence(): Promise<boolean | null> {
  try {
    if (!navigator.storage?.persist) return null;
    return await navigator.storage.persist();
  } catch {
    return null;
  }
}
