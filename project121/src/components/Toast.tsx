import { useSyncExternalStore } from 'react';

interface ToastItem {
  id: number;
  text: string;
  kind: 'info' | 'error';
  action?: { label: string; run: () => void };
}

let items: ToastItem[] = [];
let n = 0;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach((l) => l());

export function toast(text: string, opts: { kind?: 'info' | 'error'; action?: ToastItem['action']; ms?: number } = {}): void {
  const id = ++n;
  items = [...items.slice(-2), { id, text, kind: opts.kind ?? 'info', action: opts.action }];
  emit();
  setTimeout(() => dismiss(id), opts.ms ?? (opts.action ? 6000 : 3500));
}

/** Toast with an Undo button. */
export function toastUndo(text: string, undo: () => void): void {
  toast(text, { action: { label: 'Undo', run: undo } });
}

function dismiss(id: number) {
  items = items.filter((t) => t.id !== id);
  emit();
}

export function Toasts() {
  const list = useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => items,
  );
  return (
    <div className="toasts" aria-live="polite" role="status">
      {list.map((t) => (
        <div key={t.id} className={`toast ${t.kind === 'error' ? 'error' : ''}`}>
          <span className="grow">{t.text}</span>
          {t.action && (
            <button
              type="button"
              className="btn small"
              onClick={() => {
                t.action!.run();
                dismiss(t.id);
              }}
            >
              {t.action.label}
            </button>
          )}
          <button type="button" className="icon-btn" aria-label="Dismiss" onClick={() => dismiss(t.id)} style={{ width: 32, height: 32 }}>
            ×
          </button>
        </div>
      ))}
    </div>
  );
}
