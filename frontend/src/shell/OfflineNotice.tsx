import { useSyncExternalStore } from 'react';
import { getLang, onLangChange, t } from '../i18n';

function subscribe(onChange: () => void) {
  addEventListener('online', onChange);
  addEventListener('offline', onChange);
  return () => {
    removeEventListener('online', onChange);
    removeEventListener('offline', onChange);
  };
}

const isOffline = () => !navigator.onLine;

// The notice speaks the board's chosen language, not the browser's.
export function OfflineNotice() {
  const offline = useSyncExternalStore(subscribe, isOffline, () => false);
  const lang = useSyncExternalStore(onLangChange, getLang, getLang);

  return (
    <div className="offline" role="status" lang={lang} hidden={!offline}>
      {offline && (
        <p>
          <strong>{t('shell.offlineTitle')}</strong> {t('shell.offlineBody')}
        </p>
      )}
    </div>
  );
}
