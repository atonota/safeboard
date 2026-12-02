import markup from './overview.html?raw';
import './overview.css';

export const sections = [
  { id: 'genel', label: 'Genel' },
  { id: 'iptaller', label: 'İptaller' },
  { id: 'akis', label: 'Burndown' },
  { id: 'pr', label: 'PR’lar' },
  { id: 'engeller', label: 'Engeller' },
  { id: 'umbrella', label: 'Şemsiye işler' },
  { id: 'yuk', label: 'İş yükü' },
];

export function Overview() {
  return <main id="overview" dangerouslySetInnerHTML={{ __html: markup }} />;
}
