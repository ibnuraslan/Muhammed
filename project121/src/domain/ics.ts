/**
 * Minimal RFC 5545 calendar export. Events use floating-free local times with
 * an explicit TZID so calendar apps place them on the correct civil date.
 */

import { addDays, type CivilDate } from './date';

export interface IcsEvent {
  uid: string;
  title: string;
  date: CivilDate;
  /** minutes from midnight, or null for an all-day event */
  start: number | null;
  durationMin: number;
  description?: string;
}

function esc(s: string): string {
  return s.replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
}

function fold(line: string): string {
  const out: string[] = [];
  let rest = line;
  while (rest.length > 74) {
    out.push(rest.slice(0, 74));
    rest = ' ' + rest.slice(74);
  }
  out.push(rest);
  return out.join('\r\n');
}

function local(date: CivilDate, minutes: number): string {
  const day = addDays(date, Math.floor(minutes / 1440));
  const m = ((minutes % 1440) + 1440) % 1440;
  return `${day.replace(/-/g, '')}T${String(Math.floor(m / 60)).padStart(2, '0')}${String(m % 60).padStart(2, '0')}00`;
}

export function buildIcs(events: IcsEvent[], tz: string, stampIso: string): string {
  const stamp = stampIso.replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//PROJECT 121//EN', 'CALSCALE:GREGORIAN', `X-WR-TIMEZONE:${tz}`];
  for (const e of events) {
    lines.push('BEGIN:VEVENT', `UID:${e.uid}@project121.local`, `DTSTAMP:${stamp}`);
    if (e.start === null) {
      lines.push(`DTSTART;VALUE=DATE:${e.date.replace(/-/g, '')}`, `DTEND;VALUE=DATE:${addDays(e.date, 1).replace(/-/g, '')}`);
    } else {
      lines.push(`DTSTART;TZID=${tz}:${local(e.date, e.start)}`, `DTEND;TZID=${tz}:${local(e.date, e.start + Math.max(1, e.durationMin))}`);
    }
    lines.push(fold(`SUMMARY:${esc(e.title)}`));
    if (e.description) lines.push(fold(`DESCRIPTION:${esc(e.description)}`));
    lines.push('END:VEVENT');
  }
  lines.push('END:VCALENDAR');
  return lines.join('\r\n') + '\r\n';
}
