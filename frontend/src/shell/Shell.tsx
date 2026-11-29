import { useEffect } from 'react';
import type { ReactNode } from 'react';
import { MantineProvider, UnstyledButton } from '@mantine/core';
import { colorVariables, theme } from './theme';
import { sections } from '../features/overview/Overview';

export function Shell({ children, start }: { children: ReactNode; start: () => void }) {
  useEffect(start, [start]);

  return (
    <MantineProvider theme={theme} cssVariablesResolver={colorVariables} defaultColorScheme="auto">
      <header className="bar">
        <div className="bar-in">
          <div className="brand">
            <span className="logo" aria-hidden="true">S</span>
            <h1>SAFeBoard</h1>
          </div>
          <div className="ctl">
            <span className="live" id="live">
              <span className="dot" aria-hidden="true" />
              <span id="ago">Yükleniyor</span>
            </span>
            <UnstyledButton className="btn" id="pause" aria-pressed={false}>Durdur</UnstyledButton>
            <UnstyledButton className="btn" id="refresh">Yenile</UnstyledButton>
          </div>
        </div>
      </header>
      <p className="sr" id="announce" role="status" />
      <div className="shell-content">
        <nav className="section-nav" aria-label="Bu sayfada">
        <p>Bu sayfada</p>
        <div className="nav">
          {sections.map(({ id, label }) => <a key={id} href={`#${id}`} data-sec={id}>{label}</a>)}
        </div>
        </nav>
        {children}
      </div>
    </MantineProvider>
  );
}
