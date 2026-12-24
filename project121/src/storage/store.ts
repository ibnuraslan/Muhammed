/**
 * In-memory mirror of the local database with write-through persistence.
 * Data volumes are small (hundreds to a few thousand records), so everything
 * except media blobs is loaded once at start-up. UI components read a
 * synchronous snapshot via useSyncExternalStore; mutations update the snapshot
 * immediately and persist in a single IndexedDB transaction.
 */

import { useSyncExternalStore } from 'react';
import * as db from './db';
import { defaultChannels, defaultSingletons } from './defaults';
import { COLLECTIONS, SINGLETON_KEYS, type CollectionName, type Collections, type Singletons } from './schema';

export type CollectionState = { [K in CollectionName]: Record<string, Collections[K]> };

export interface AppState {
  ready: boolean;
  kv: Singletons;
  col: CollectionState;
  storageError: string | null;
}

type Listener = () => void;

function emptyCollections(): CollectionState {
  const c = {} as CollectionState;
  for (const name of COLLECTIONS) (c as Record<string, unknown>)[name] = {};
  return c;
}

/** Deep-merge stored singleton with defaults so new fields get default values. */
function withDefaults<T>(stored: unknown, def: T): T {
  if (stored === undefined || stored === null) return def;
  if (Array.isArray(def) || typeof def !== 'object' || def === null) return stored as T;
  const out: Record<string, unknown> = { ...(def as Record<string, unknown>) };
  for (const [k, v] of Object.entries(stored as Record<string, unknown>)) {
    const d = (def as Record<string, unknown>)[k];
    out[k] = d && typeof d === 'object' && !Array.isArray(d) && v && typeof v === 'object' && !Array.isArray(v) ? withDefaults(v, d) : v;
  }
  return out as T;
}

export class Store {
  private state: AppState = { ready: false, kv: defaultSingletons(), col: emptyCollections(), storageError: null };
  private listeners = new Set<Listener>();
  private errorListeners = new Set<(msg: string) => void>();

  getState = (): AppState => this.state;

  subscribe = (l: Listener): (() => void) => {
    this.listeners.add(l);
    return () => this.listeners.delete(l);
  };

  onError(l: (msg: string) => void): () => void {
    this.errorListeners.add(l);
    return () => this.errorListeners.delete(l);
  }

  private emit(): void {
    for (const l of this.listeners) l();
  }

  private fail(err: unknown): void {
    const msg = err instanceof db.StorageError ? err.message : `Could not save: ${(err as Error)?.message ?? err}`;
    this.state = { ...this.state, storageError: msg };
    this.emit();
    for (const l of this.errorListeners) l(msg);
  }

  async load(): Promise<void> {
    try {
      const { kv, collections } = await db.loadAll();
      const defs = defaultSingletons();
      const merged = {} as Record<string, unknown>;
      for (const key of SINGLETON_KEYS) merged[key] = withDefaults(kv[key], defs[key]);
      const col = emptyCollections();
      for (const name of COLLECTIONS) {
        const map: Record<string, unknown> = {};
        for (const rec of collections[name] as { id: string }[]) map[rec.id] = rec;
        (col as Record<string, unknown>)[name] = map;
      }
      this.state = { ready: true, kv: merged as unknown as Singletons, col, storageError: null };
      if (!Object.keys(col.channels).length) {
        await this.putMany('channels', defaultChannels(new Date().toISOString()));
      }
    } catch (err) {
      // Keep the app usable in memory, but say clearly that nothing will persist.
      this.state = { ...this.state, ready: true };
      this.fail(err);
    }
    this.emit();
  }

  async setKV<K extends keyof Singletons>(key: K, value: Singletons[K]): Promise<void> {
    this.state = { ...this.state, kv: { ...this.state.kv, [key]: value } };
    this.emit();
    try {
      await db.writeBatch([{ kind: 'kv', store: 'kv', key, value }]);
    } catch (e) {
      this.fail(e);
    }
  }

  async updateKV<K extends keyof Singletons>(key: K, fn: (v: Singletons[K]) => Singletons[K]): Promise<void> {
    return this.setKV(key, fn(this.state.kv[key]));
  }

  async put<C extends CollectionName>(name: C, rec: Collections[C]): Promise<void> {
    return this.putMany(name, [rec]);
  }

  async putMany<C extends CollectionName>(name: C, recs: Collections[C][]): Promise<void> {
    if (!recs.length) return;
    const map = { ...this.state.col[name] } as Record<string, Collections[C]>;
    for (const r of recs) map[(r as { id: string }).id] = r;
    this.state = { ...this.state, col: { ...this.state.col, [name]: map } };
    this.emit();
    try {
      await db.writeBatch(recs.map((value) => ({ kind: 'put' as const, store: name, value })));
    } catch (e) {
      this.fail(e);
    }
  }

  async remove<C extends CollectionName>(name: C, ids: string[]): Promise<void> {
    const map = { ...this.state.col[name] } as Record<string, Collections[C]>;
    for (const id of ids) delete map[id];
    this.state = { ...this.state, col: { ...this.state.col, [name]: map } };
    this.emit();
    try {
      await db.writeBatch(ids.map((key) => ({ kind: 'delete' as const, store: name, key })));
    } catch (e) {
      this.fail(e);
    }
  }

  /** Atomic multi-collection write (used by restore). Throws instead of partially applying. */
  async applyBatch(ops: db.WriteOp[]): Promise<void> {
    await db.writeBatch(ops);
    await this.load();
  }

  clearError(): void {
    this.state = { ...this.state, storageError: null };
    this.emit();
  }

  /** For tests. */
  reset(): void {
    this.state = { ready: false, kv: defaultSingletons(), col: emptyCollections(), storageError: null };
  }
}

export const store = new Store();

export function useAppState(): AppState {
  return useSyncExternalStore(store.subscribe, store.getState, store.getState);
}

export function useKV<K extends keyof Singletons>(key: K): Singletons[K] {
  const s = useAppState();
  return s.kv[key];
}

export function useCollection<C extends CollectionName>(name: C): Record<string, Collections[C]> {
  const s = useAppState();
  return s.col[name] as Record<string, Collections[C]>;
}

export function uid(prefix = ''): string {
  const r = typeof crypto !== 'undefined' && 'randomUUID' in crypto ? crypto.randomUUID() : `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
  return prefix ? `${prefix}-${r}` : r;
}

export function nowIso(): string {
  return new Date().toISOString();
}
