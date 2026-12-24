/**
 * Grocery maths in SAR. Missing prices are never guessed: totals report how
 * many items are unpriced instead.
 */

export type Unit = 'g' | 'kg' | 'ml' | 'L' | 'piece' | 'dozen' | 'pack' | 'can' | 'bunch';

const MASS: Partial<Record<Unit, number>> = { g: 1, kg: 1000 };
const VOLUME: Partial<Record<Unit, number>> = { ml: 1, L: 1000 };
const COUNT: Partial<Record<Unit, number>> = { piece: 1, dozen: 12 };

/** Convert a quantity between compatible units; returns null when incompatible. */
export function convert(qty: number, from: Unit, to: Unit): number | null {
  if (from === to) return qty;
  for (const table of [MASS, VOLUME, COUNT]) {
    if (table[from] !== undefined && table[to] !== undefined) return (qty * table[from]!) / table[to]!;
  }
  return null;
}

export interface GroceryEntry {
  id: string;
  name: string;
  group: string;
  foodId: string | null;
  qty: number;
  unit: Unit;
  /** Price in SAR for `priceQty` of `priceUnit` (e.g. 6.5 SAR per 1 L). null = unknown. */
  price: number | null;
  priceQty: number;
  priceUnit: Unit;
  have: number; // inventory already at home, in `unit`
  bought: boolean;
  weekOf: string; // YYYY-MM-DD (week start)
  notes: string;
  deletedAt: string | null;
}

export function lineCost(e: Pick<GroceryEntry, 'qty' | 'unit' | 'price' | 'priceQty' | 'priceUnit' | 'have'>): number | null {
  if (e.price === null || e.price === undefined || !(e.priceQty > 0)) return null;
  const need = Math.max(0, e.qty - (e.have || 0));
  const inPriceUnits = convert(need, e.unit, e.priceUnit);
  if (inPriceUnits === null) return null;
  return Math.round((inPriceUnits / e.priceQty) * e.price * 100) / 100;
}

export function weekTotal(entries: GroceryEntry[]): { total: number; unpriced: number; incompatible: number } {
  let total = 0, unpriced = 0, incompatible = 0;
  for (const e of entries) {
    if (e.deletedAt) continue;
    if (e.price === null) {
      unpriced++;
      continue;
    }
    const c = lineCost(e);
    if (c === null) incompatible++;
    else total += c;
  }
  return { total: Math.round(total * 100) / 100, unpriced, incompatible };
}

export function formatSAR(n: number): string {
  return `${n.toFixed(2)} SAR`;
}
