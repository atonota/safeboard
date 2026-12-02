import enGB from './en-GB.json';
import tr from './tr.json';

// The board speaks two languages. en-GB is the default.
// Order of choice: the address (?lang=tr), then the saved choice, then en-GB.
export type Lang = 'en-GB' | 'tr';
type Messages = Record<string, string>;

export const LANGS: readonly { code: Lang; name: string }[] = [
  { code: 'en-GB', name: 'English' },
  { code: 'tr', name: 'Türkçe' },
];
const messages: Record<Lang, Messages> = { 'en-GB': enGB, tr };
const locales: Record<Lang, string> = { 'en-GB': 'en-GB', tr: 'tr-TR' };
const STORE_KEY = 'safeboard.lang';
const EVENT = 'safeboard:lang';

function parse(value: string | null | undefined): Lang | null {
  const v = (value || '').trim().toLowerCase();
  if (v === 'tr' || v === 'tr-tr') return 'tr';
  if (v === 'en' || v === 'en-gb') return 'en-GB';
  return null;
}

function saved(): string | null {
  try { return localStorage.getItem(STORE_KEY); } catch { return null; }
}

function save(lang: Lang) {
  try { localStorage.setItem(STORE_KEY, lang); } catch { /* the page works without storage */ }
}

function writeAddress(lang: Lang) {
  const url = new URL(location.href);
  if (url.searchParams.get('lang') === lang) return;
  url.searchParams.set('lang', lang);
  history.replaceState(history.state, '', url);
}

export function resolveLang(search = location.search, stored = saved()): Lang {
  return parse(new URLSearchParams(search).get('lang')) ?? parse(stored) ?? 'en-GB';
}

let current: Lang = resolveLang();

export function getLang(): Lang { return current; }
export function locale(): string { return locales[current]; }

/** Text for a key. `{name}` parts are filled from `vars`. A missing key shows the en-GB text. */
export function t(key: string, vars: Record<string, string | number> = {}): string {
  const text = messages[current][key] ?? messages['en-GB'][key] ?? key;
  return text.replace(/\{(\w+)\}/g, (part, name) => (name in vars ? String(vars[name]) : part));
}

const numberFormats = new Map<string, Intl.NumberFormat>();
export function num(value: number, options: Intl.NumberFormatOptions = {}): string {
  const key = locale() + JSON.stringify(options);
  let f = numberFormats.get(key);
  if (!f) { f = new Intl.NumberFormat(locale(), options); numberFormats.set(key, f); }
  return f.format(value);
}

const dateFormats = new Map<string, Intl.DateTimeFormat>();
export function date(value: Date | number | string, options: Intl.DateTimeFormatOptions): string {
  const key = locale() + JSON.stringify(options);
  let f = dateFormats.get(key);
  if (!f) { f = new Intl.DateTimeFormat(locale(), options); dateFormats.set(key, f); }
  return f.format(value instanceof Date ? value : new Date(value));
}

/** Translates `data-i18n` text and `data-i18n-<attribute>` attributes inside `root`. */
export function translateTree(root: ParentNode) {
  root.querySelectorAll<HTMLElement>('[data-i18n]').forEach((el) => { el.textContent = t(el.dataset.i18n!); });
  root.querySelectorAll<HTMLElement>('*').forEach((el) => {
    for (const { name, value } of [...el.attributes]) {
      if (name.startsWith('data-i18n-')) el.setAttribute(name.slice('data-i18n-'.length), t(value));
    }
  });
}

/** Translates an HTML string before it reaches the page. */
export function translateMarkup(html: string): string {
  const box = document.createElement('template');
  box.innerHTML = html;
  translateTree(box.content);
  return box.innerHTML;
}

function applyDocument() {
  document.documentElement.lang = current;
}

export function setLang(lang: Lang) {
  writeAddress(lang);
  save(lang);
  if (lang === current) return;
  current = lang;
  applyDocument();
  dispatchEvent(new Event(EVENT));
}

export function onLangChange(listener: () => void): () => void {
  addEventListener(EVENT, listener);
  return () => removeEventListener(EVENT, listener);
}

applyDocument();
