import { createRoot } from 'react-dom/client';
import '@mantine/core/styles.layer.css';
import './shell/tokens.css';
import './shell/shell.css';
import { installKeyboardFocus } from './shell/focus';
import { Overview } from './features/overview/Overview';
import { Shell } from './shell/Shell';

installKeyboardFocus();

function startDashboard() {
  void import('./features/overview/dashboard.js').catch(() => {
    const message = 'Pano yüklenemedi. Sayfayı yeniden açın.';
    document.getElementById('ago')!.textContent = message;
    document.getElementById('announce')!.textContent = message;
  });
}

createRoot(document.getElementById('root')!).render(
  <Shell start={startDashboard}>
    <Overview />
  </Shell>,
);
