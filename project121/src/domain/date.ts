/**
 * Civil-date arithmetic. Daily records use 'YYYY-MM-DD' strings in the
 * programme's IANA time zone. We count calendar days with an integer day
 * number (days since 1970-01-01 in the proleptic Gregorian calendar), never
 * by subtracting millisecond timestamps, so DST/UTC offsets cannot cause
 * off-by-one errors.
 */

export type CivilDate = string; // 'YYYY-MM-DD'

const DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/;

/** Howard Hinnant's days_from_civil. */
export function civilToDayNumber(y: number, m: number, d: number): number {
  const yy = m <= 2 ? y - 1 : y;
  const era = Math.floor(yy / 400);
  const yoe = yy - era * 400;
  const mp = (m + 9) % 12;
  const doy = Math.floor((153 * mp + 2) / 5) + d - 1;
  const doe = yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy;
  return era * 146097 + doe - 719468;
}

export function dayNumberToCivil(n: number): { y: number; m: number; d: number } {
  const z = n + 719468;
  const era = Math.floor(z / 146097);
  const doe = z - era * 146097;
  const yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
  const y = yoe + era * 400;
  const doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
  const mp = Math.floor((5 * doy + 2) / 153);
  const d = doy - Math.floor((153 * mp + 2) / 5) + 1;
  const m = mp < 10 ? mp + 3 : mp - 9;
  return { y: m <= 2 ? y + 1 : y, m, d };
}

export function isValidDate(s: string): boolean {
  const m = DATE_RE.exec(s);
  if (!m) return false;
  const y = +m[1], mo = +m[2], d = +m[3];
  if (mo < 1 || mo > 12 || d < 1 || d > 31) return false;
  const back = dayNumberToCivil(civilToDayNumber(y, mo, d));
  return back.y === y && back.m === mo && back.d === d;
}

export function toDayNumber(date: CivilDate): number {
  const m = DATE_RE.exec(date);
  if (!m) throw new Error(`Invalid date: ${date}`);
  return civilToDayNumber(+m[1], +m[2], +m[3]);
}

export function fromDayNumber(n: number): CivilDate {
  const { y, m, d } = dayNumberToCivil(n);
  return `${String(y).padStart(4, '0')}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
}

export function addDays(date: CivilDate, days: number): CivilDate {
  return fromDayNumber(toDayNumber(date) + days);
}

/** b − a in calendar days. */
export function diffDays(a: CivilDate, b: CivilDate): number {
  return toDayNumber(b) - toDayNumber(a);
}

/** 0 = Sunday … 6 = Saturday. */
export function weekday(date: CivilDate): number {
  // 1970-01-01 was a Thursday (4).
  return (((toDayNumber(date) + 4) % 7) + 7) % 7;
}

export const WEEKDAY_SHORT = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
export const WEEKDAY_LONG = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MONTH_SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export function formatHuman(date: CivilDate, opts: { weekday?: boolean; year?: boolean } = {}): string {
  const { y, m, d } = dayNumberToCivil(toDayNumber(date));
  const wd = opts.weekday === false ? '' : `${WEEKDAY_SHORT[weekday(date)]} `;
  return `${wd}${d} ${MONTH_SHORT[m - 1]}${opts.year ? ` ${y}` : ''}`;
}

function partsIn(tz: string, now: Date): Record<string, string> {
  let fmt: Intl.DateTimeFormat;
  try {
    fmt = new Intl.DateTimeFormat('en-CA', {
      timeZone: tz,
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hourCycle: 'h23',
    });
  } catch {
    fmt = new Intl.DateTimeFormat('en-CA', {
      year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
    });
  }
  const out: Record<string, string> = {};
  for (const p of fmt.formatToParts(now)) out[p.type] = p.value;
  return out;
}

/** The civil date "today" in the given IANA zone. */
export function todayIn(tz: string, now: Date = new Date()): CivilDate {
  const p = partsIn(tz, now);
  return `${p.year}-${p.month}-${p.day}`;
}

/** Minutes since local midnight in the given zone (0–1439). */
export function minutesNowIn(tz: string, now: Date = new Date()): number {
  const p = partsIn(tz, now);
  const h = +p.hour % 24;
  return h * 60 + +p.minute;
}

export function isValidTimeZone(tz: string): boolean {
  try {
    new Intl.DateTimeFormat('en', { timeZone: tz });
    return true;
  } catch {
    return false;
  }
}

/** 'HH:MM' ⇄ minutes. */
export function parseHM(s: string): number | null {
  const m = /^(\d{1,2}):(\d{2})$/.exec(s.trim());
  if (!m) return null;
  const h = +m[1], mi = +m[2];
  if (h > 24 || mi > 59 || (h === 24 && mi !== 0)) return null;
  return h * 60 + mi;
}

export function formatHM(min: number): string {
  const v = ((Math.round(min) % 1440) + 1440) % 1440;
  return `${String(Math.floor(v / 60)).padStart(2, '0')}:${String(v % 60).padStart(2, '0')}`;
}

export function formatDuration(min: number): string {
  const m = Math.max(0, Math.round(min));
  if (m < 60) return `${m}m`;
  const h = Math.floor(m / 60);
  const r = m % 60;
  return r ? `${h}h ${r}m` : `${h}h`;
}

/** Inclusive range of civil dates. */
export function dateRange(start: CivilDate, end: CivilDate): CivilDate[] {
  const a = toDayNumber(start), b = toDayNumber(end);
  const out: CivilDate[] = [];
  for (let i = a; i <= b; i++) out.push(fromDayNumber(i));
  return out;
}

/** All civil dates in a 'YYYY-MM' month. */
export function monthDates(ym: string): CivilDate[] {
  const y = Number(ym.slice(0, 4));
  const m = Number(ym.slice(5, 7));
  const next = m === 12 ? `${y + 1}-01-01` : `${y}-${String(m + 1).padStart(2, '0')}-01`;
  return dateRange(`${ym}-01`, addDays(next, -1));
}

/** Shift a 'YYYY-MM' month by n months. */
export function addMonths(ym: string, n: number): string {
  const total = Number(ym.slice(0, 4)) * 12 + (Number(ym.slice(5, 7)) - 1) + n;
  return `${Math.floor(total / 12)}-${String((total % 12) + 1).padStart(2, '0')}`;
}
