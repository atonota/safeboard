import { useEffect } from 'react';
import type { ReactNode } from 'react';
import { MantineProvider, UnstyledButton } from '@mantine/core';
import { colorVariables, theme } from './theme';
import { OfflineNotice } from './OfflineNotice';
type Destination = {
  path: string;
  title: string;
  sections?: readonly { id: string; label: string }[];
};

type ShellProps = {
  children: ReactNode;
  start: () => void;
  screens: readonly Destination[];
  current: Destination;
  filters?: ReactNode;
};

export function Shell({ children, start, screens, current, filters }: ShellProps) {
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
        <OfflineNotice />
      </header>
      <p className="sr" id="announce" role="status" />
      {filters}
      <div className="shell-content">
        <div className="section-nav">
          <nav aria-label="Ekranlar" className="screen-nav">
            {screens.map(({ path, title }) => (
              <a key={path} href={path + location.search} aria-current={path === current.path ? 'page' : undefined}>
                {title}
              </a>
            ))}
          </nav>
          {current.sections && (
            <nav aria-label="Bu sayfada">
              <p>Bu sayfada</p>
              <div className="nav">
                {current.sections.map(({ id, label }) => <a key={id} href={`#${id}`} data-sec={id}>{label}</a>)}
              </div>
            </nav>
          )}
        </div>
        {children}
      </div>
    </MantineProvider>
  );
}
