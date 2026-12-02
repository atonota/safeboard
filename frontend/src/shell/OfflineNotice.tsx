import { useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';

const MESSAGES = {
  tr: { title: 'Çevrimdışısınız.', body: 'İnternet bağlantısı yok. Pano son okunan veriyi gösteriyor.' },
  'en-GB': { title: 'You are offline.', body: 'There is no internet connection. The board shows the last data it read.' },
} as const;

function subscribe(onChange: () => void) {
  const updateNotice = () => {
    const notice = document.querySelector('.offline');
    const before = notice?.getBoundingClientRect().height ?? 0;
    const scrollTop = window.scrollY;

    // Keep the same content in view even at scroll position zero.
    flushSync(onChange);
    const delta = (notice?.getBoundingClientRect().height ?? 0) - before;
    if (delta !== 0) {
      window.scrollTo({ top: scrollTop + delta, behavior: 'instant' });
    }
  };
  addEventListener('online', updateNotice);
  addEventListener('offline', updateNotice);
  return () => {
    removeEventListener('online', updateNotice);
    removeEventListener('offline', updateNotice);
  };
}

const isOffline = () => !navigator.onLine;

// Turkish for Turkish readers, British English for everyone else.
function language(): keyof typeof MESSAGES {
  return (navigator.languages?.[0] ?? navigator.language ?? 'tr').toLowerCase().startsWith('tr') ? 'tr' : 'en-GB';
}

export function OfflineNotice() {
  const offline = useSyncExternalStore(subscribe, isOffline, () => false);
  const lang = language();
  const text = MESSAGES[lang];

  return (
    <div className="offline" role="status" lang={lang} hidden={!offline}>
      {offline && (
        <p>
          <strong>{text.title}</strong> {text.body}
        </p>
      )}
    </div>
  );
}
