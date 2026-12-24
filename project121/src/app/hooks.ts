import { useEffect, useMemo, useState } from 'react';
import { computeDay, type DayPlan } from '../domain/daily';
import { minutesNowIn, todayIn, type CivilDate } from '../domain/date';
import type { TaskOccurrence } from '../domain/tasks';
import { useAppState } from '../storage/store';
import { lessonsByTrack } from './content';

/** Re-renders every 30 s so "today" and the current block stay correct across midnight. */
export function useClock(intervalMs = 30_000): Date {
  const [now, setNow] = useState(() => new Date());
  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), intervalMs);
    const onVis = () => document.visibilityState === 'visible' && setNow(new Date());
    document.addEventListener('visibilitychange', onVis);
    return () => {
      clearInterval(t);
      document.removeEventListener('visibilitychange', onVis);
    };
  }, [intervalMs]);
  return now;
}

export function useToday(): { today: CivilDate; minute: number; now: Date; tz: string } {
  const s = useAppState();
  const now = useClock();
  const tz = s.kv.programme.timezone;
  return { today: todayIn(tz, now), minute: minutesNowIn(tz, now), now, tz };
}

export function useOccurrenceMap(): Map<string, TaskOccurrence> {
  const s = useAppState();
  return useMemo(() => new Map(Object.entries(s.col.occurrences)), [s.col.occurrences]);
}

export function useDayPlan(date: CivilDate): DayPlan {
  const s = useAppState();
  const { today } = useToday();
  const occ = useOccurrenceMap();
  return useMemo(
    () =>
      computeDay({
        date,
        today,
        programme: s.kv.programme,
        schedule: s.kv.schedule,
        settings: s.kv.settings,
        profile: s.kv.profile,
        tasks: Object.values(s.col.tasks),
        occurrences: occ,
        sessions: Object.values(s.col.sessions),
        attempts: Object.values(s.col.attempts),
        lessons: lessonsByTrack(),
      }),
    [date, today, s.kv.programme, s.kv.schedule, s.kv.settings, s.kv.profile, s.col.tasks, occ, s.col.sessions, s.col.attempts],
  );
}

export function useOnline(): boolean {
  const [online, setOnline] = useState(typeof navigator === 'undefined' ? true : navigator.onLine);
  useEffect(() => {
    const on = () => setOnline(true);
    const off = () => setOnline(false);
    window.addEventListener('online', on);
    window.addEventListener('offline', off);
    return () => {
      window.removeEventListener('online', on);
      window.removeEventListener('offline', off);
    };
  }, []);
  return online;
}

export function usePrefersReducedMotion(): boolean {
  const s = useAppState();
  const [sys, setSys] = useState(() => typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches);
  useEffect(() => {
    if (typeof matchMedia === 'undefined') return;
    const mq = matchMedia('(prefers-reduced-motion: reduce)');
    const h = () => setSys(mq.matches);
    mq.addEventListener('change', h);
    return () => mq.removeEventListener('change', h);
  }, []);
  const pref = s.kv.settings.reducedMotion;
  return pref === 'on' ? true : pref === 'off' ? false : sys;
}
