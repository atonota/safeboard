import markup from './overview.html?raw';
import './overview.css';

export const sections = [
  { id: 'genel', label: 'Genel' },
  { id: 'akis', label: 'Burndown' },
  { id: 'pr', label: 'PR’lar' },
  { id: 'engeller', label: 'Engeller' },
  { id: 'yuk', label: 'İş yükü' },
  { id: 'umbrella', label: 'Şemsiye işler' },
  { id: 'stopped', label: 'Duran işler' },
];

export function Overview() {
  return <main id="overview" dangerouslySetInnerHTML={{ __html: markup }} />;
}
