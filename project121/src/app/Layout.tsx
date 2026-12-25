import { useEffect, useState, type ReactNode } from 'react';
import { TaskEditor } from '../components/TaskEditor';
import { Toasts } from '../components/Toast';
import { Icon } from '../components/ui';
import { diffDays, formatHuman } from '../domain/date';
import { positionOf } from '../domain/programme';
import { store, useAppState } from '../storage/store';
import { useOnline, useToday } from './hooks';
import { useRoute } from './router';
import { useUpdatePrompt } from './pwa';

const TABS = [
  { id: 'today', label: 'Today', icon: 'today' },
  { id: 'train', label: 'Train', icon: 'train' },
  { id: 'learn', label: 'Learn', icon: 'learn' },
  { id: 'plan', label: 'Plan', icon: 'plan' },
  { id: 'progress', label: 'Progress', icon: 'progress' },
] as const;

export function Layout({ children }: { children: ReactNode }) {
  const s = useAppState();
  const route = useRoute();
  const online = useOnline();
  const { today } = useToday();
  const [quickAdd, setQuickAdd] = useState(false);
  const update = useUpdatePrompt();
  const section = route.parts[0] ?? 'today';
  const pos = positionOf(s.kv.programme, today);
  const sub =
    pos.kind === 'day'
      ? `Day ${pos.day} of ${s.kv.programme.days} · ${pos.phase.name}`
      : pos.kind === 'before'
        ? `Starts in ${pos.daysUntil} day${pos.daysUntil === 1 ? '' : 's'}`
        : pos.kind === 'final'
          ? 'Final review day'
          : 'Programme complete';

  const settings = s.kv.settings;
  useEffect(() => {
    const root = document.documentElement;
    const apply = () => {
      const dark = settings.theme === 'dark' || (settings.theme === 'system' && matchMedia('(prefers-color-scheme: dark)').matches);
      root.dataset.theme = dark ? 'dark' : 'light';
      document.querySelector('meta[name="theme-color"]')?.setAttribute('content', dark ? '#000000' : '#f5f5f7');
    };
    apply();
    root.dataset.motion = settings.reducedMotion === 'on' ? 'reduce' : '';
    const mq = matchMedia('(prefers-color-scheme: dark)');
    mq.addEventListener('change', apply);
    document.title = settings.appName || 'PROJECT 121';
    return () => mq.removeEventListener('change', apply);
  }, [settings.theme, settings.reducedMotion, settings.appName]);

  const backupDue =
    settings.onboardingDone &&
    settings.backupReminderDays > 0 &&
    (Object.keys(s.col.sessions).length + Object.keys(s.col.attempts).length + Object.keys(s.col.occurrences).length > 0) &&
    (!settings.lastBackupAt || diffDays(settings.lastBackupAt.slice(0, 10), today) >= settings.backupReminderDays);

  return (
    <>
      <a href="#main" className="sr-only">
        Skip to content
      </a>
      <header className="app-header">
        <div className="title">
          <strong className="wordmark">{settings.appName || 'PROJECT 121'}</strong>
          <span>
            {formatHuman(today)} · {sub}
          </span>
        </div>
        {!online && <span className="offline-pill">Offline</span>}
        <button type="button" className="icon-btn" aria-label="Quick add task" onClick={() => setQuickAdd(true)}>
          <Icon name="plus" />
        </button>
        <a className="icon-btn" href="#/settings" aria-label="Settings" aria-current={section === 'settings' ? 'page' : undefined}>
          <Icon name="settings" />
        </a>
      </header>
      <main className="page" id="main" tabIndex={-1}>
        {s.storageError && (
          <div className="banner danger" role="alert">
            <span className="grow">{s.storageError}</span>
            <button type="button" className="btn small" onClick={() => store.clearError()}>
              Dismiss
            </button>
          </div>
        )}
        {update.needRefresh && (
          <div className="banner info" role="status">
            <span className="grow">A new version is ready. Your data stays on this device.</span>
            <button type="button" className="btn small primary" onClick={update.apply}>
              Reload
            </button>
          </div>
        )}
        {backupDue && section === 'today' && (
          <div className="banner warn">
            <span className="grow">Your data lives only in this browser. It’s been a while since your last backup.</span>
            <a className="btn small" href="#/settings/data">
              Back up
            </a>
          </div>
        )}
        {children}
      </main>
      <nav className="bottom-nav" aria-label="Primary">
        {TABS.map((t) => (
          <a key={t.id} href={`#/${t.id}`} aria-current={section === t.id || (t.id === 'today' && section === 'nutrition') ? 'page' : undefined}>
            <span className="nav-ico">
              <Icon name={t.icon} />
            </span>
            {t.label}
          </a>
        ))}
      </nav>
      <Toasts />
      {quickAdd && <TaskEditor onClose={() => setQuickAdd(false)} />}
    </>
  );
}
