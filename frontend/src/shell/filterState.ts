import { useSyncExternalStore } from 'react';

export const teams = [
  { value: 'team-a', label: 'Team A' },
  { value: 'team-b', label: 'Team B' },
  { value: 'team-safe', label: 'Team SAFe' },
  { value: 'other', label: 'Diğer' },
];

export const statuses = [
  { value: 'backlog', label: 'Birikimde' }, { value: 'todo', label: 'Sırada' },
  { value: 'in_progress', label: 'Sürüyor' }, { value: 'in_review', label: 'İncelemede' },
  { value: 'blocked', label: 'Bekliyor' }, { value: 'done', label: 'Bitti' },
  { value: 'cancelled', label: 'İptal' },
];

export const ranges = [
  { value: 'today', label: 'Bugün' }, { value: '7d', label: 'Son 7 gün' },
  { value: 'sprint', label: 'Bu sprint' }, { value: 'custom', label: 'Özel aralık' },
];

export const filterKeys = ['team', 'agent', 'status', 'range', 'from', 'to'] as const;
export type FilterState = Record<(typeof filterKeys)[number], string>;
export type FilterField = 'team' | 'agent' | 'status' | 'range';

export function validDate(value: string) {
  if (!/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(value) || value.startsWith('0000')) return false;
  const date = new Date(value + 'T00:00:00Z');
  return Number.isFinite(date.valueOf()) && date.toISOString().slice(0, 10) === value;
}

export function readFilters(search = location.search): FilterState {
  const params = new URLSearchParams(search);
  const get = (key: string) => params.get(key) ?? '';
  const many = (key: string, valid: (value: string) => boolean) =>
    [...new Set(get(key).split(',').filter(valid))].join(',');
  const team = teams.find(({ value, label }) => value === get('team') || label === get('team'))?.value ?? '';
  const from = get('from');
  const to = get('to');
  const range = get('range');
  const custom = range === 'custom' && validDate(from) && validDate(to) && from <= to;
  return {
    team,
    agent: many('agent', (id) => /^[A-Za-z0-9_-]{1,128}$/.test(id)),
    status: many('status', (id) => statuses.some(({ value }) => value === id)),
    range: custom || range === 'today' || range === '7d' ? range : '',
    from: custom ? from : '',
    to: custom ? to : '',
  };
}

const changeEvent = 'safeboard:address-change';
export function subscribeAddress(change: () => void) {
  addEventListener(changeEvent, change);
  addEventListener('popstate', change);
  return () => {
    removeEventListener(changeEvent, change);
    removeEventListener('popstate', change);
  };
}

export function useAddress() {
  return useSyncExternalStore(subscribeAddress, () => location.search);
}

export function writeAddress(values: Record<string, string>, replace = false) {
  const url = new URL(location.href);
  for (const [key, value] of Object.entries(values)) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  if (url.href === location.href) return;
  if (replace) history.replaceState(history.state, '', url);
  else history.pushState(history.state, '', url);
  dispatchEvent(new Event(changeEvent));
}

export function filterQuery() {
  return new URLSearchParams(Object.entries(readFilters()).filter(([, value]) => value)).toString();
}

export function saveFilters(fields: readonly FilterField[], values: FilterState) {
  writeAddress(Object.fromEntries(filterKeys.filter((key) =>
    fields.some((field) => field === key || field === 'range' && (key === 'from' || key === 'to')),
  ).map((key) => [key, values[key]])));
}

export function clearFilters(fields: readonly FilterField[]) {
  saveFilters(fields, readFilters(''));
}
