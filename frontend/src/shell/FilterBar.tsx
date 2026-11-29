import { Button, Drawer, MultiSelect, Select, TextInput } from '@mantine/core';
import { useMediaQuery, useReducedMotion } from '@mantine/hooks';
import { useEffect, useRef, useState } from 'react';
import {
  clearFilters, ranges, readFilters, saveFilters, statuses, teams, useAddress, validDate, writeAddress,
} from './filterState';
import type { FilterField, FilterState } from './filterState';

export type FilterAgent = { value: string; label: string; team: string };
const labels = { team: 'Takım', agent: 'Ajan', status: 'Durum', range: 'Tarih' };
const options = { team: teams, status: statuses, range: ranges };
const dateFormat = new Intl.DateTimeFormat('tr', {
  dateStyle: 'full', timeZone: 'UTC',
});
const displayDate = (date: string) => validDate(date) ? dateFormat.format(new Date(date + 'T00:00:00Z')) : '';
const selectClasses = { input: 'filter-input', dropdown: 'filter-dropdown', option: 'filter-option', pill: 'filter-chip' };

function FilterFields({ value, fields, agents, change }: {
  value: FilterState;
  fields: readonly FilterField[];
  agents: FilterAgent[];
  change: (state: FilterState) => void;
}) {
  const agentOptions = agents.filter((agent) => !value.team ||
    teams.find((team) => team.value === value.team)?.label === agent.team);
  const reversed = value.range === 'custom' && !!value.from && !!value.to && value.from > value.to;
  return (
    <div className="filter-fields">
      {fields.includes('team') && <Select classNames={selectClasses} label={labels.team} data={teams}
        value={value.team || null} placeholder="Bütün takımlar" clearable clearButtonProps={{ 'aria-label': 'Takımı temizle' }}
        maxDropdownHeight={320} onChange={(team) => {
          const matching = new Set(agents.filter((agent) => !team || teams.find(
            (option) => option.value === team)?.label === agent.team).map((agent) => agent.value));
          change({ ...value, team: team ?? '', agent: agents.length
            ? value.agent.split(',').filter((id) => matching.has(id)).join(',') : value.agent });
        }} />}
      {fields.includes('agent') && <MultiSelect classNames={selectClasses} label={labels.agent}
        placeholder="Bütün ajanlar" data={agentOptions} searchable nothingFoundMessage="Ajan bulunamadı."
        maxDropdownHeight={320} value={value.agent.split(',').filter(Boolean)}
        onChange={(agent) => change({ ...value, agent: agent.join(',') })} />}
      {fields.includes('status') && <MultiSelect classNames={selectClasses} label={labels.status}
        placeholder="Bütün durumlar" data={statuses} maxDropdownHeight={320}
        value={value.status.split(',').filter(Boolean)}
        onChange={(status) => change({ ...value, status: status.join(',') })} />}
      {fields.includes('range') && <div className="filter-date">
        <fieldset>
          <legend>{labels.range}</legend>
          <div className="filter-periods">
            {ranges.map(({ value: range, label }) => <Button type="button" key={range}
              className="filter-button" aria-pressed={(value.range || 'sprint') === range}
              onClick={() => change({ ...value, range: range === 'sprint' ? '' : range, from: '', to: '' })}>
              {label}
            </Button>)}
          </div>
        </fieldset>
        {value.range === 'custom' && <div className="filter-periods">
          <TextInput classNames={selectClasses} type="date" label="Başlangıç" value={value.from}
            description={displayDate(value.from)} onChange={(event) => change({ ...value, from: event.currentTarget.value })} />
          <TextInput classNames={selectClasses} type="date" label="Bitiş" value={value.to}
            description={displayDate(value.to)} error={reversed && 'Bitiş tarihi başlangıçtan önce olamaz.'}
            onChange={(event) => change({ ...value, to: event.currentTarget.value })} />
        </div>}
      </div>}
    </div>
  );
}

function complete(state: FilterState) {
  return state.range !== 'custom' || validDate(state.from) && validDate(state.to) && state.from <= state.to;
}

export function FilterBar({ fields, agents }: { fields: readonly FilterField[]; agents: FilterAgent[] }) {
  const search = useAddress();
  const active = readFilters(search);
  const wide = useMediaQuery('(min-width: 600px)', false, { getInitialValueInEffect: false });
  const reducedMotion = useReducedMotion();
  const motion = getComputedStyle(document.documentElement);
  const duration = Number.parseFloat(motion.getPropertyValue('--sb-dur'));
  const [open, setOpen] = useState(false);
  const [drawerVisible, setDrawerVisible] = useState(false);
  const [draft, setDraft] = useState(active);
  const [custom, setCustom] = useState<{ search: string; value: FilterState }>();
  const trigger = useRef<HTMLButtonElement>(null);
  const restoreInline = useRef(false);
  const inline = useRef<HTMLDivElement>(null);
  const chips = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (fields.includes('agent') && agents.length && active.agent) {
      const known = new Set(agents.filter((agent) => !active.team ||
        teams.find((team) => team.value === active.team)?.label === agent.team).map((agent) => agent.value));
      const agent = active.agent.split(',').filter((id) => known.has(id)).join(',');
      if (agent !== active.agent) writeAddress({ agent }, true);
    }
  }, [active.agent, active.team, agents, fields]);

  const selected = fields.flatMap((field) => {
    if (!active[field]) return [];
    const labelsByValue = field === 'agent' ? agents : options[field];
    const values = active[field].split(',').map((id) => labelsByValue.find(({ value }) => value === id)?.label || id);
    return [{ field, label: field === 'range' && active.range === 'custom'
      ? displayDate(active.from) + ' – ' + displayDate(active.to) : values.join(', ') }];
  });

  function saveInline(value: FilterState) {
    if (complete(value)) {
      setCustom(undefined);
      saveFilters(fields, value);
    } else {
      saveFilters(fields.filter((field) => field !== 'range'), value);
      setCustom({ search: location.search, value });
    }
  }

  function remove(field: FilterField, index: number) {
    const next = chips.current?.querySelectorAll('button')[index + 1];
    (next ?? trigger.current ?? inline.current?.querySelector<HTMLElement>('input, button'))?.focus();
    clearFilters([field]);
  }

  const inlineLayout = wide && !drawerVisible;
  useEffect(() => {
    if (inlineLayout && restoreInline.current) {
      inline.current?.querySelector<HTMLElement>('input, button')?.focus();
      restoreInline.current = false;
    }
  }, [inlineLayout]);

  return (
    <section className="filter-bar" aria-label="Pano süzgeçleri">
      {!inlineLayout && <Button className="filter-button" ref={trigger} aria-haspopup="dialog" aria-expanded={open}
        onClick={() => { setDraft(active); setDrawerVisible(true); setOpen(true); }}>
        Süzgeçler{selected.length ? ' ' + selected.length : ''}
      </Button>}
      {inlineLayout && <div className="filter-inline" ref={inline}>
        <FilterFields fields={fields} agents={agents} value={custom?.search === search ? custom.value : active} change={saveInline} />
        {selected.length > 0 && <Button className="filter-button" onClick={() => {
          setCustom(undefined);
          inline.current?.querySelector<HTMLElement>('input, button')?.focus();
          clearFilters(fields);
        }}>Temizle</Button>}
      </div>}
      {selected.length > 0 && <div className="filter-chips" ref={chips}>
        {selected.map(({ field, label }, index) => <span key={field} className="filter-chip">
          {labels[field]}: {label}
          <button type="button" className="filter-remove" aria-label={`Süzgeci kaldır: ${label}`}
            onClick={() => remove(field, index)}>×</button>
        </span>)}
      </div>}
      {!inlineLayout && <Drawer opened={open} onClose={() => setOpen(false)} title="Süzgeçler"
        closeButtonProps={{ 'aria-label': 'Süzgeçleri kapat' }} position="bottom" size="auto"
        transitionProps={{ transition: 'slide-up', duration: reducedMotion ? 0 : duration,
          timingFunction: motion.getPropertyValue('--sb-ease').trim(),
          onExited: () => { restoreInline.current = wide; setDrawerVisible(false); } }}
        classNames={{ content: 'filter-drawer', header: 'filter-drawer', close: 'filter-remove' }}>
        <FilterFields fields={fields} agents={agents} value={draft} change={setDraft} />
        <div className="filter-actions">
          <Button className="filter-button" onClick={() => setDraft(readFilters(''))}>Hepsini temizle</Button>
          <Button className="filter-button" disabled={!complete(draft)} onClick={() => {
            saveFilters(fields, draft);
            setOpen(false);
          }}>Sonuçları göster</Button>
        </div>
      </Drawer>}
    </section>
  );
}
