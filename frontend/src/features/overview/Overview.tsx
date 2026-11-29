import { useState } from 'react';
import markup from './overview.html?raw';
import { translateMarkup } from '../../i18n';
import './overview.css';

// Section labels are message keys. The shell translates them.
export const sections = [
  { id: 'genel', label: 'section.summary' },
  { id: 'akis', label: 'section.burndown' },
  { id: 'pr', label: 'section.prs' },
  { id: 'engeller', label: 'section.blockers' },
  { id: 'yuk', label: 'section.workload' },
];

export function Overview() {
  // The markup is set once. Later language changes translate the live page in place,
  // so the dashboard keeps its elements and listeners.
  const [html] = useState(() => translateMarkup(markup));
  return <main id="overview" dangerouslySetInnerHTML={{ __html: html }} />;
}
