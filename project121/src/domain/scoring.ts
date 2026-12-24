/**
 * Daily completion = completed eligible planned actions / eligible planned actions.
 * Legitimate skips (rest, illness, medical hold, skip-with-reason) are excluded
 * from the denominator and reported separately. Ad-hoc completions are counted
 * separately and never inflate the score. No weights: every action counts once.
 */

export type ActionState = 'done' | 'open' | 'excused' | 'rest';

export interface ScoredAction {
  id: string;
  planned: boolean;
  state: ActionState;
}

export interface DayScore {
  eligible: number;
  completed: number;
  excused: number;
  adHocDone: number;
  /** null when nothing eligible was planned. */
  ratio: number | null;
  label: string;
}

export function scoreDay(actions: ScoredAction[]): DayScore {
  const planned = actions.filter((a) => a.planned);
  const excused = planned.filter((a) => a.state === 'excused' || a.state === 'rest').length;
  const eligibleList = planned.filter((a) => a.state === 'done' || a.state === 'open');
  const completed = eligibleList.filter((a) => a.state === 'done').length;
  const adHocDone = actions.filter((a) => !a.planned && a.state === 'done').length;
  const eligible = eligibleList.length;
  if (eligible === 0) {
    return { eligible: 0, completed: 0, excused, adHocDone, ratio: null, label: 'Recovery / no tasks planned' };
  }
  const ratio = completed / eligible;
  return { eligible, completed, excused, adHocDone, ratio, label: `${completed} of ${eligible} planned actions` };
}
