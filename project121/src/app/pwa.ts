import { useSyncExternalStore } from 'react';

/**
 * Service-worker registration with an explicit "Reload" prompt. Uses the
 * vite-plugin-pwa virtual module (Workbox). Registration is skipped in dev
 * and where service workers are unsupported.
 */

let needRefresh = false;
let updateSW: ((reload?: boolean) => Promise<void>) | null = null;
const listeners = new Set<() => void>();

export async function registerServiceWorker(): Promise<void> {
  if (import.meta.env.DEV || typeof navigator === 'undefined' || !('serviceWorker' in navigator)) return;
  try {
    const { registerSW } = await import('virtual:pwa-register');
    updateSW = registerSW({
      immediate: true,
      onNeedRefresh() {
        needRefresh = true;
        listeners.forEach((l) => l());
      },
      onRegisterError(err: unknown) {
        console.warn('Offline support unavailable', err);
      },
    });
  } catch (err) {
    console.warn('Offline support unavailable', err);
  }
}

export function useUpdatePrompt(): { needRefresh: boolean; apply: () => void } {
  const v = useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => needRefresh,
  );
  return { needRefresh: v, apply: () => void updateSW?.(true) };
}
