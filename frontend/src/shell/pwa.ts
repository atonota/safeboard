// Registers the service worker of the built page.
// Browsers allow service workers only on localhost and secure (https) addresses.
export function registerServiceWorker() {
  if (!import.meta.env.PROD || !window.isSecureContext || !('serviceWorker' in navigator)) return;
  addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {
      // The board works without the service worker; only offline start is lost.
    });
  });
}
