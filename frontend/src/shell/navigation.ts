import { Overview, sections } from '../features/overview/Overview';

export const screens = [
  { path: '/', title: 'Genel bakış', Screen: Overview, sections, filterFields: ['team', 'agent', 'status', 'range'] as const },
];
