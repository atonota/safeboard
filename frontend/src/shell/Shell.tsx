import { useEffect, useState, useSyncExternalStore } from 'react';
import type { ReactNode } from 'react';
import { MantineProvider, UnstyledButton } from '@mantine/core';
import { colorVariables, theme } from './theme';
import { LANGS, getLang, onLangChange, setLang, t } from '../i18n';
import { OfflineNotice } from './OfflineNotice';

type Destination = {
  path: string;
  /** Message key of the screen name. */
  title: string;
  /** `label` is a message key. */
  sections?: readonly { id: string; label: string }[];
};

type ShellProps = {
  children: ReactNode;
  start: () => void;
  screens: readonly Destination[];
  current: Destination;
  filters?: ReactNode;
};

function LanguageSwitch() {
  const lang = useSyncExternalStore(onLangChange, getLang);
  return (
    <div className="lang" role="group" aria-label={t('shell.language')}>
      {LANGS.map(({ code, name }) => (
        <UnstyledButton key={code} className="btn" lang={code} aria-pressed={code === lang} onClick={() => setLang(code)}>
          {name}
        </UnstyledButton>
      ))}
    </div>
  );
}

export function Shell({ children, start, screens, current, filters }: ShellProps) {
  useSyncExternalStore(onLangChange, getLang);
  // The dashboard owns these two texts after it starts. React writes them only once.
  const [first] = useState(() => ({ loading: t('shell.loading'), pause: t('shell.pause') }));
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
              <span id="ago">{first.loading}</span>
            </span>
            <UnstyledButton className="btn" id="pause" aria-pressed={false}>{first.pause}</UnstyledButton>
            <UnstyledButton className="btn" id="refresh">{t('shell.refresh')}</UnstyledButton>
          </div>
          <LanguageSwitch />
        </div>
        <OfflineNotice />
      </header>
      <p className="sr" id="announce" role="status" />
      {filters}
      <div className="shell-content">
        <div className="section-nav">
          <nav aria-label={t('shell.screens')} className="screen-nav">
            {screens.map(({ path, title }) => (
              <a key={path} href={path + location.search} aria-current={path === current.path ? 'page' : undefined}>
                {t(title)}
              </a>
            ))}
          </nav>
          {current.sections && (
            <nav aria-label={t('shell.onThisPage')}>
              <p>{t('shell.onThisPage')}</p>
              <div className="nav">
                {current.sections.map(({ id, label }) => <a key={id} href={`#${id}`} data-sec={id}>{t(label)}</a>)}
              </div>
            </nav>
          )}
        </div>
        {children}
      </div>
    </MantineProvider>
  );
}
