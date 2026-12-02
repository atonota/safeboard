import { createRoot } from 'react-dom/client';
import '@mantine/core/styles.layer.css';
import './shell/tokens.css';
import './shell/shell.css';
import { installKeyboardFocus } from './shell/focus';
import { registerServiceWorker } from './shell/pwa';
import { screens } from './shell/navigation';
import { Shell } from './shell/Shell';
import { t } from './i18n';

installKeyboardFocus();
registerServiceWorker();

function startDashboard() {
  void import('./features/overview/dashboard.js').catch(() => {
    const message = t('app.loadFailed');
    document.getElementById('ago')!.textContent = message;
    document.getElementById('announce')!.textContent = message;
  });
}

const current = screens.find((screen) => screen.path === location.pathname) ?? screens[0];
const { Screen } = current;

createRoot(document.getElementById('root')!).render(
  <Shell start={startDashboard} screens={screens} current={current}>
    <Screen />
  </Shell>,
);
