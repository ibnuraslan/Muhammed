import { describe, expect, it } from 'vitest';
import { addDays, dateRange, diffDays, formatHM, isValidDate, minutesNowIn, parseHM, todayIn, weekday } from '../src/domain/date';
import { DEFAULT_PROGRAMME, dateForDay, finalReviewDate, lastProgrammeDate, positionOf, previewStartChange } from '../src/domain/programme';
import { blockAt, solveDay, templateToItems, validateTemplate, type TemplateBlock } from '../src/domain/schedule';
import { DEFAULT_TEMPLATES, WORKDAY } from '../src/content/schedules';
import { occurrenceKey, splitSeries, tasksForDate, validateTask, type TaskOccurrence, type TaskTemplate } from '../src/domain/tasks';
import { scoreDay } from '../src/domain/scoring';
import { dueCards, newReviewState, review } from '../src/domain/srs';
import { countFillers, countWords } from '../src/domain/filler';
import { convert, lineCost, weekTotal, type GroceryEntry } from '../src/domain/grocery';
import { buildIcs } from '../src/domain/ics';
import { decryptText, encryptText } from '../src/domain/crypto';

describe('civil dates', () => {
  it('maps programme days exactly', () => {
    expect(dateForDay(DEFAULT_PROGRAMME, 1)).toBe('2026-12-25');
    expect(dateForDay(DEFAULT_PROGRAMME, 121)).toBe('2027-04-24');
    expect(lastProgrammeDate(DEFAULT_PROGRAMME)).toBe('2027-04-24');
    expect(finalReviewDate(DEFAULT_PROGRAMME)).toBe('2027-04-25');
    expect(dateRange('2026-12-25', '2027-04-24')).toHaveLength(121);
  });
  it('handles month/year boundaries and leap rules', () => {
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01');
    expect(addDays('2027-02-28', 1)).toBe('2027-03-01');
    expect(addDays('2028-02-28', 1)).toBe('2028-02-29');
    expect(diffDays('2026-12-25', '2027-04-25')).toBe(121);
    expect(isValidDate('2027-02-29')).toBe(false);
    expect(isValidDate('2028-02-29')).toBe(true);
    expect(weekday('2026-12-25')).toBe(5); // Friday
  });
  it('computes today in Asia/Riyadh without UTC drift', () => {
    // 21:30 UTC on 24 Dec = 00:30 on 25 Dec in Riyadh (UTC+3)
    const t = new Date('2026-12-24T21:30:00Z');
    expect(todayIn('Asia/Riyadh', t)).toBe('2026-12-25');
    expect(todayIn('UTC', t)).toBe('2026-12-24');
    expect(minutesNowIn('Asia/Riyadh', t)).toBe(30);
    // Device in another zone: the programme still uses its own zone.
    expect(todayIn('America/New_York', t)).toBe('2026-12-24');
  });
  it('parses and formats times', () => {
    expect(parseHM('05:00')).toBe(300);
    expect(parseHM('24:00')).toBe(1440);
    expect(parseHM('25:00')).toBeNull();
    expect(formatHM(1275)).toBe('21:15');
  });
});

describe('programme position', () => {
  it('distinguishes before, days, final review and after', () => {
    expect(positionOf(DEFAULT_PROGRAMME, '2026-12-24')).toEqual({ kind: 'before', daysUntil: 1 });
    const d1 = positionOf(DEFAULT_PROGRAMME, '2026-12-25');
    expect(d1.kind === 'day' && d1.day === 1 && d1.week === 1 && d1.phase.n === 1 && d1.daysRemaining === 120).toBe(true);
    const d121 = positionOf(DEFAULT_PROGRAMME, '2027-04-24');
    expect(d121.kind === 'day' && d121.day === 121 && d121.phase.n === 5).toBe(true);
    expect(positionOf(DEFAULT_PROGRAMME, '2027-04-25').kind).toBe('final');
    expect(positionOf(DEFAULT_PROGRAMME, '2027-04-26')).toEqual({ kind: 'after', daysAfter: 1 });
  });
  it('previews start date changes without rewriting history', () => {
    const p = previewStartChange(DEFAULT_PROGRAMME, '2027-01-01', ['2026-12-25', '2027-01-05']);
    expect(p.outside).toBe(1);
    expect(p.newFinal).toBe('2027-05-02');
  });
});

describe('schedule solver', () => {
  it('fits the default workday with no conflicts and protects sleep', () => {
    const { anchors, items } = templateToItems(WORKDAY);
    const sol = solveDay(anchors, items);
    expect(sol.conflicts).toEqual([]);
    expect(sol.unplaced).toEqual([]);
    const sleep = sol.blocks.find((b) => b.id === 'sleep')!;
    expect(sleep.duration).toBe(465); // 7h45m
    expect(blockAt(sol.blocks, 120)?.id).toBe('sleep'); // 02:00 falls in the cross-midnight block
    expect(blockAt(sol.blocks, 8 * 60)?.id).toBe('office');
  });
  it('every default template validates', () => {
    for (const t of DEFAULT_TEMPLATES) expect(validateTemplate(t), t.id).toEqual([]);
  });
  it('reports overbooking honestly and never touches anchors', () => {
    const { anchors, items } = templateToItems(WORKDAY);
    const big = { id: 'x', title: 'Two-hour edit', duration: 120, earliest: 16 * 60, latest: 21 * 60 + 15, priority: 3, category: 'channel' as const };
    const sol = solveDay(anchors, [...items, big]);
    expect(sol.overbooked).toBe(true);
    const u = sol.unplaced.find((x) => x.item.id === 'x')!;
    expect(u.reason).toMatch(/largest free gap/);
    expect(sol.blocks.find((b) => b.id === 'sleep')!.start).toBe(21 * 60 + 15);
    expect(sol.blocks.find((b) => b.id === 'mosque-pm')!.duration).toBe(180);
  });
  it('detects overlapping anchors', () => {
    const a: TemplateBlock = { id: 'a', title: 'A', start: 600, end: 700, category: 'office', fixed: true, protected: true };
    const b: TemplateBlock = { id: 'b', title: 'B', start: 650, end: 720, category: 'prayer', fixed: true, protected: true };
    expect(solveDay([a, b], []).conflicts).toHaveLength(1);
  });
  it('shortens to minDuration when needed', () => {
    const a: TemplateBlock = { id: 'a', title: 'A', start: 0, end: 600, category: 'sleep', fixed: true, protected: true };
    const b: TemplateBlock = { id: 'b', title: 'B', start: 620, end: 1440, category: 'office', fixed: true, protected: true };
    const sol = solveDay([a, b], [{ id: 'w', title: 'Workout', duration: 40, minDuration: 15, earliest: 600, latest: 640, priority: 1, category: 'training' }]);
    expect(sol.blocks.find((x) => x.id === 'w')).toMatchObject({ duration: 20, shortened: true });
  });
  it('places timed tasks at their exact time or reports conflict', () => {
    const { anchors, items } = templateToItems(WORKDAY);
    const sol = solveDay(anchors, [...items, { id: 't', title: 'Call', duration: 15, preferredStart: 9 * 60, exact: true, earliest: 9 * 60, latest: 9 * 60 + 15, priority: 2, category: 'task' }]);
    expect(sol.unplaced[0].item.id).toBe('t');
  });
});

const NOW = '2026-12-20T10:00:00.000Z';
function task(p: Partial<TaskTemplate>): TaskTemplate {
  return {
    id: 't1', title: 'Task', notes: '', category: 'personal', tags: [], priority: 2, durationMin: null, time: null, deadline: null, reminder: false,
    recurrence: { type: 'daily', start: '2026-12-25' }, channelId: null, subtasks: [], energy: null, order: 0, archived: false, deletedAt: null, createdAt: NOW, updatedAt: NOW, ...p,
  };
}

describe('tasks & recurrence', () => {
  it('produces exactly one occurrence per scheduled date, idempotently', () => {
    const t = task({});
    const occ = new Map<string, TaskOccurrence>();
    const a = tasksForDate([t], occ, '2026-12-26');
    const b = tasksForDate([t], occ, '2026-12-26');
    expect(a).toHaveLength(1);
    expect(a[0].key).toBe(occurrenceKey('t1', '2026-12-26'));
    expect(b[0].key).toBe(a[0].key);
    expect(tasksForDate([t], occ, '2026-12-24')).toHaveLength(0);
  });
  it('weekday recurrence and moved occurrences', () => {
    const t = task({ recurrence: { type: 'weekdays', days: [5], start: '2026-12-01' } });
    const occ = new Map<string, TaskOccurrence>();
    expect(tasksForDate([t], occ, '2026-12-25')).toHaveLength(1); // Friday
    expect(tasksForDate([t], occ, '2026-12-26')).toHaveLength(0);
    occ.set('t1@2026-12-25', { id: 't1@2026-12-25', templateId: 't1', date: '2026-12-25', status: 'moved', movedTo: '2026-12-26', completedAt: null, planned: true, updatedAt: NOW });
    expect(tasksForDate([t], occ, '2026-12-25')).toHaveLength(0);
    const moved = tasksForDate([t], occ, '2026-12-26');
    expect(moved).toHaveLength(1);
    expect(moved[0].status).toBe('open');
  });
  it('splitting a series keeps history on the old template', () => {
    const [old, next] = splitSeries(task({}), '2027-01-10', { title: 'New' }, 't2', NOW);
    expect(old.recurrence).toMatchObject({ until: '2027-01-09' });
    expect(next.recurrence).toMatchObject({ start: '2027-01-10' });
    const occ = new Map<string, TaskOccurrence>();
    expect(tasksForDate([old, next], occ, '2027-01-09').map((d) => d.title)).toEqual(['Task']);
    expect(tasksForDate([old, next], occ, '2027-01-10').map((d) => d.title)).toEqual(['New']);
  });
  it('validates input', () => {
    expect(validateTask({ title: '  ' })).toContain('Title is required.');
    expect(validateTask({ title: 'ok', durationMin: 0 })).toHaveLength(1);
  });
});

describe('daily score', () => {
  it('excludes excused/rest from the denominator and handles zero eligible', () => {
    expect(scoreDay([{ id: 'a', planned: true, state: 'done' }, { id: 'b', planned: true, state: 'open' }, { id: 'c', planned: true, state: 'excused' }, { id: 'd', planned: false, state: 'done' }]))
      .toMatchObject({ eligible: 2, completed: 1, excused: 1, adHocDone: 1, ratio: 0.5 });
    expect(scoreDay([{ id: 'r', planned: true, state: 'rest' }])).toMatchObject({ ratio: null, label: 'Recovery / no tasks planned' });
  });
});

describe('spaced repetition', () => {
  it('schedules intervals and caps the queue', () => {
    let s = newReviewState('c1', 'ar', '2026-12-25');
    s = review(s, 'good', '2026-12-25');
    expect(s.due).toBe('2026-12-26');
    s = review(s, 'good', '2026-12-26');
    expect(s.interval).toBeGreaterThanOrEqual(2);
    const again = review(s, 'again', '2026-12-28');
    expect(again.interval).toBe(1);
    expect(again.lapses).toBe(1);
    const many = Array.from({ length: 50 }, (_, i) => newReviewState(`c${i}`, 'ar', '2026-12-01'));
    expect(dueCards(many, '2026-12-25', 20)).toHaveLength(20);
  });
});

describe('filler heuristic', () => {
  it('counts whole phrases, not substrings, and skips verb "like"', () => {
    const r = countFillers('You know, I like tea. It was, like, basically fine, things like that. Unlike you know-how.', ['you know', 'like', 'basically', 'things like that']);
    const get = (p: string) => r.find((x) => x.phrase === p)!.count;
    expect(get('things like that')).toBe(1);
    expect(get('like')).toBe(1); // "I like tea" excluded, "unlike" not a match, phrase-internal like masked
    expect(get('basically')).toBe(1);
    expect(get('you know')).toBe(1); // "you know-how" is not the filler
    expect(countWords('Hello there, friend.')).toBe(3);
  });
});

describe('grocery', () => {
  const e = (p: Partial<GroceryEntry>): GroceryEntry => ({ id: 'g', name: 'Milk', group: 'dairy', foodId: 'milk', qty: 7, unit: 'L', price: 6, priceQty: 1, priceUnit: 'L', have: 0, bought: false, weekOf: '2026-12-25', notes: '', deletedAt: null, ...p });
  it('converts units and never guesses missing prices', () => {
    expect(convert(1500, 'g', 'kg')).toBe(1.5);
    expect(convert(2, 'dozen', 'piece')).toBe(24);
    expect(convert(1, 'kg', 'L')).toBeNull();
    expect(lineCost(e({}))).toBe(42);
    expect(lineCost(e({ qty: 500, unit: 'ml' }))).toBe(3);
    expect(lineCost(e({ have: 2 }))).toBe(30);
    expect(weekTotal([e({}), e({ id: 'x', price: null })])).toEqual({ total: 42, unpriced: 1, incompatible: 0 });
  });
});

describe('calendar export', () => {
  it('writes TZID local times on the correct date', () => {
    const ics = buildIcs([{ uid: 'a', title: 'Workout, legs', date: '2026-12-25', start: 965, durationMin: 40 }], 'Asia/Riyadh', '2026-12-24T10:00:00.000Z');
    expect(ics).toContain('DTSTART;TZID=Asia/Riyadh:20261225T160500');
    expect(ics).toContain('DTEND;TZID=Asia/Riyadh:20261225T164500');
    expect(ics).toContain('SUMMARY:Workout\\, legs');
  });
});

describe('encrypted backup', () => {
  it('round-trips and rejects a wrong password', async () => {
    const env = await encryptText('{"a":1}', 'correct horse');
    expect(await decryptText(env, 'correct horse')).toBe('{"a":1}');
    await expect(decryptText(env, 'wrong password')).rejects.toThrow(/Wrong password/);
  }, 20000);
});
