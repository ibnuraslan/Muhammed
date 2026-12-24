import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './styles/app.css';
import { App } from './app/App';
import { loadLessons } from './app/content';
import { registerServiceWorker } from './app/pwa';
import { store } from './storage/store';

const root = createRoot(document.getElementById('root')!);

async function boot() {
  root.render(
    <div style={{ padding: 24, color: 'var(--text-2)' }} role="status">
      Loading…
    </div>,
  );
  await Promise.all([store.load(), loadLessons()]);
  root.render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
  void registerServiceWorker();
}

boot().catch((err) => {
  console.error(err);
  root.render(
    <div style={{ padding: 24 }} role="alert">
      <h1>Something went wrong while starting.</h1>
      <p>Your saved data has not been changed. Try reloading. If the problem continues, open Settings › Data after reloading to export a backup.</p>
      <button type="button" onClick={() => location.reload()}>
        Reload
      </button>
    </div>,
  );
});
