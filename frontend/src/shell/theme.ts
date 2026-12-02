import { createTheme } from '@mantine/core';

export const theme = createTheme({
  focusRing: 'never',
  fontFamily: 'var(--sb-font)',
  headings: { fontFamily: 'var(--sb-font)' },
  fontSizes: {
    xs: 'var(--sb-fs-sm)',
    sm: 'var(--sb-fs-sm)',
    md: 'var(--sb-fs-md)',
    lg: 'var(--sb-fs-lg)',
    xl: 'var(--sb-fs-xl)',
  },
  spacing: {
    xs: 'var(--sb-space-2)',
    sm: 'var(--sb-space-3)',
    md: 'var(--sb-space-4)',
    lg: 'var(--sb-space-5)',
    xl: 'var(--sb-space-6)',
  },
  defaultRadius: 'sm',
  radius: {
    xs: 'var(--sb-radius-control)',
    sm: 'var(--sb-radius-control)',
    md: 'var(--sb-radius-inner)',
    lg: 'var(--sb-radius-card)',
    xl: 'var(--sb-radius-pill)',
  },
  shadows: {
    xs: 'var(--sb-shadow)',
    sm: 'var(--sb-shadow)',
    md: 'var(--sb-shadow)',
    lg: 'var(--sb-shadow)',
    xl: 'var(--sb-shadow)',
  },
});

export const colorVariables = () => ({
  variables: {
    '--mantine-color-body': 'var(--sb-page)',
    '--mantine-color-text': 'var(--sb-ink)',
    '--mantine-color-dimmed': 'var(--sb-muted)',
    '--mantine-color-placeholder': 'var(--sb-muted)',
    '--mantine-color-anchor': 'var(--sb-link)',
    '--mantine-primary-color-filled': 'var(--sb-accent)',
  },
  light: {},
  dark: {},
});
