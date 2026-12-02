export function installKeyboardFocus() {
  const root = document.documentElement;
  const usePointer = () => root.classList.remove('kbd');

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Tab') root.classList.add('kbd');
  }, true);
  document.addEventListener('pointerdown', usePointer, true);
  document.addEventListener('touchstart', usePointer, { capture: true, passive: true });
}
