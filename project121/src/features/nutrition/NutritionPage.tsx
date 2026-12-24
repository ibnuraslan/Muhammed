import { useMemo, useState } from 'react';
import { useToday } from '../../app/hooks';
import { toast } from '../../components/Toast';
import { BackLink, Field, Icon, SectionTitle, Segmented, Tick, Toggle, downloadFile } from '../../components/ui';
import { FOODS, foodById, PREP_CARDS } from '../../content/food/foods';
import { addDays, formatHuman, weekday, WEEKDAY_LONG, WEEKDAY_SHORT } from '../../domain/date';
import { formatSAR, lineCost, weekTotal, type GroceryEntry, type Unit } from '../../domain/grocery';
import { toCsv } from '../../storage/backup';
import type { MealSlot } from '../../storage/schema';
import { nowIso, store, uid, useAppState } from '../../storage/store';

const SLOTS: { id: MealSlot; label: string }[] = [
  { id: 'morning', label: 'Breakfast / morning' },
  { id: 'lunch', label: 'Lunch' },
  { id: 'snack', label: 'Snack' },
  { id: 'dinner', label: 'Dinner' },
];

export default function NutritionPage() {
  const s = useAppState();
  const { today } = useToday();
  const [tab, setTab] = useState<'today' | 'plan' | 'grocery' | 'foods' | 'prep'>('today');
  const [date, setDate] = useState(today);
  const [planDay, setPlanDay] = useState(weekday(today));
  const settings = s.kv.settings;
  const mp = s.kv.mealPlan;
  const allergies = s.kv.profile.food.allergies;

  const weekStart = addDays(today, -weekday(today));
  const groceries = Object.values(s.col.groceries).filter((g) => !g.deletedAt && g.weekOf === weekStart);

  const dayMeals = mp.days[weekday(date)];
  const loggedSlots = SLOTS.map((sl) => s.col.foodLogs[`${date}:${sl.id}`]);
  const protein = useMemo(() => {
    let lo = 0, hi = 0, kLo = 0, kHi = 0, n = 0;
    loggedSlots.forEach((l) => {
      if (!l?.done) return;
      for (const it of l.items) {
        const f = foodById(it.foodId);
        if (!f) continue;
        n++;
        lo += f.proteinG[0] * it.servings; hi += f.proteinG[1] * it.servings;
        kLo += f.energyKcal[0] * it.servings; kHi += f.energyKcal[1] * it.servings;
      }
    });
    return { lo: Math.round(lo), hi: Math.round(hi), kLo: Math.round(kLo), kHi: Math.round(kHi), n };
  }, [loggedSlots]);

  const toggleMeal = (slot: MealSlot) => {
    const id = `${date}:${slot}`;
    const prev = s.col.foodLogs[id];
    void store.put('foodLogs', { id, date, slot, done: !prev?.done, items: prev?.items ?? dayMeals?.[slot] ?? [], note: prev?.note ?? '', updatedAt: nowIso() });
  };

  const setPlanItems = (day: number, slot: MealSlot, items: { foodId: string; servings: number }[]) => {
    void store.setKV('mealPlan', { ...mp, days: { ...mp.days, [day]: { ...mp.days[day], [slot]: items } } });
  };

  const generateGrocery = async () => {
    const need = new Map<string, number>();
    for (let d = 0; d < 7; d++) for (const sl of SLOTS) for (const it of mp.days[d]?.[sl.id] ?? []) need.set(it.foodId, (need.get(it.foodId) ?? 0) + it.servings);
    if (mp.liverWeekday !== null) need.set('chicken-liver', Math.max(need.get('chicken-liver') ?? 0, 1));
    const entries: GroceryEntry[] = [];
    for (const [foodId, servings] of need) {
      const f = foodById(foodId);
      if (!f) continue;
      if (groceries.some((g) => g.foodId === foodId)) continue;
      const qty = Math.ceil((servings / f.servingsPerBuyUnit) * 10) / 10;
      const unit = f.buyUnit as Unit;
      const price = s.kv.prices[foodId];
      entries.push({ id: uid('groc'), name: f.name, group: f.group, foodId, qty, unit, price: price?.price ?? null, priceQty: price?.qty ?? 1, priceUnit: price?.unit ?? unit, have: 0, bought: false, weekOf: weekStart, notes: `${servings} servings planned`, deletedAt: null });
    }
    await store.putMany('groceries', entries);
    toast(entries.length ? `${entries.length} items added from your meal plan` : 'Everything from the plan is already on the list');
  };

  const updateEntry = (g: GroceryEntry, patch: Partial<GroceryEntry>) => {
    const next = { ...g, ...patch };
    void store.put('groceries', next);
    if (('price' in patch || 'priceQty' in patch || 'priceUnit' in patch) && g.foodId && next.price !== null) {
      void store.setKV('prices', { ...s.kv.prices, [g.foodId]: { price: next.price, qty: next.priceQty, unit: next.priceUnit } });
    }
  };

  const total = weekTotal(groceries);
  const groups = [...new Set(groceries.map((g) => g.group))];

  return (
    <div className="stack">
      <BackLink href="#/today" label="Today" />
      <h1>Nutrition</h1>
      <p className="muted" style={{ margin: 0 }}>Regular, familiar, affordable meals. No calorie targets, no weighing, no “good/bad” foods, no required supplements.</p>
      {allergies && <div className="banner warn">Your allergies/intolerances: {allergies}. Swap any listed food for one that suits you.</div>}
      <Segmented value={tab} onChange={setTab} label="Nutrition section" options={[{ value: 'today', label: 'Today' }, { value: 'plan', label: 'Week plan' }, { value: 'grocery', label: 'Groceries' }, { value: 'foods', label: 'Foods' }, { value: 'prep', label: 'Prep & safety' }]} />

      {tab === 'today' && (
        <>
          <div className="row">
            <input type="date" aria-label="Date" value={date} onChange={(e) => setDate(e.target.value)} />
          </div>
          <div className="card list">
            {SLOTS.map((sl, i) => {
              const log = loggedSlots[i];
              const items = log?.items ?? dayMeals?.[sl.id] ?? [];
              return (
                <div key={sl.id} className={`list-item ${log?.done ? 'done' : ''}`}>
                  <Tick checked={!!log?.done} onChange={() => toggleMeal(sl.id)} label={`${sl.label} eaten`} />
                  <div className="main">
                    <div className="t">{sl.label}</div>
                    <div className="s">{items.map((it) => `${foodById(it.foodId)?.name ?? it.foodId}${it.servings !== 1 ? ` ×${it.servings}` : ''}`).join(', ') || 'Your usual meal'}</div>
                  </div>
                </div>
              );
            })}
          </div>
          {mp.liverWeekday === weekday(date) && <div className="banner info">Planned small liver portion today (about 50–75 g). Cook to 74 °C; no vitamin A supplements alongside.</div>}
          <div className="card stack-sm">
            <strong>Hydration</strong>
            <small className="muted">{mp.hydrationNote}</small>
          </div>
          {(settings.proteinEstimates || settings.energyEstimates) && (
            <div className="card stack-sm">
              <strong>Educational estimate for checked meals</strong>
              {protein.n === 0 ? (
                <small className="muted">Tick meals to see a rough range.</small>
              ) : (
                <>
                  {settings.proteinEstimates && <span>Protein: roughly {protein.lo}–{protein.hi} g</span>}
                  {settings.energyEstimates && <span>Energy: roughly {protein.kLo}–{protein.kHi} kcal</span>}
                </>
              )}
              <small className="faint">Ranges from typical household servings; real values vary. Not a target or prescription. If you have a medical condition or special dietary needs, ask a clinician or dietitian.</small>
            </div>
          )}
          <div className="card stack-sm">
            <Toggle checked={settings.proteinEstimates} onChange={(v) => void store.setKV('settings', { ...settings, proteinEstimates: v })} label="Show educational protein estimates" hint="Off by default. Shows a rough range only." />
            <Toggle checked={settings.energyEstimates} onChange={(v) => void store.setKV('settings', { ...settings, energyEstimates: v })} label="Show educational energy (kcal) estimates" hint="Off by default. No calorie goals are ever set." />
          </div>
          <small className="faint">Fasting days: eat and drink in your permitted windows and keep training gentle — use the Fasting day template in Plan.</small>
        </>
      )}

      {tab === 'plan' && (
        <>
          <div className="chips" role="group" aria-label="Weekday">
            {WEEKDAY_SHORT.map((d, i) => (
              <button key={d} type="button" className="chip" aria-pressed={planDay === i} onClick={() => setPlanDay(i)}>{d}</button>
            ))}
          </div>
          <h2>{WEEKDAY_LONG[planDay]}</h2>
          {SLOTS.map((sl) => {
            const items = mp.days[planDay]?.[sl.id] ?? [];
            return (
              <div key={sl.id} className="card stack-sm">
                <strong>{sl.label}</strong>
                {items.map((it, idx) => (
                  <div key={idx} className="row">
                    <span className="grow">{foodById(it.foodId)?.name ?? it.foodId}<br /><small className="faint">{foodById(it.foodId)?.serving}</small></span>
                    <input type="number" aria-label="Servings" min={0.5} step={0.5} value={it.servings} style={{ width: 70 }} onChange={(e) => setPlanItems(planDay, sl.id, items.map((x, j) => (j === idx ? { ...x, servings: Math.max(0.5, Number(e.target.value) || 1) } : x)))} />
                    <button type="button" className="icon-btn" aria-label="Remove" onClick={() => setPlanItems(planDay, sl.id, items.filter((_, j) => j !== idx))}><Icon name="trash" size={18} /></button>
                  </div>
                ))}
                <select aria-label={`Add food to ${sl.label}`} value="" onChange={(e) => e.target.value && setPlanItems(planDay, sl.id, [...items, { foodId: e.target.value, servings: 1 }])}>
                  <option value="">+ Add food…</option>
                  {FOODS.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
                </select>
              </div>
            );
          })}
          <div className="card stack-sm">
            <Field label="Occasional liver day (optional)" hint="At most one small portion a week; skip entirely if you prefer.">
              <select value={mp.liverWeekday ?? ''} onChange={(e) => void store.setKV('mealPlan', { ...mp, liverWeekday: e.target.value === '' ? null : Number(e.target.value) })}>
                <option value="">None</option>
                {WEEKDAY_LONG.map((d, i) => <option key={d} value={i}>{d}</option>)}
              </select>
            </Field>
            <button type="button" className="btn small" onClick={() => { for (let d = 0; d < 7; d++) if (d !== planDay) void 0; void store.setKV('mealPlan', { ...mp, days: Object.fromEntries(Array.from({ length: 7 }, (_, d) => [d, mp.days[planDay]])) as typeof mp.days }); toast(`Copied ${WEEKDAY_LONG[planDay]} to every day`); }}>
              Copy this day to all days
            </button>
          </div>
        </>
      )}

      {tab === 'grocery' && (
        <>
          <div className="card stack-sm">
            <div className="row between">
              <strong>Week of {formatHuman(weekStart)}</strong>
              <span>{total.total > 0 ? formatSAR(total.total) : '—'}</span>
            </div>
            {(total.unpriced > 0 || total.incompatible > 0) && <small className="muted">{total.unpriced} item(s) without a price{total.incompatible ? `, ${total.incompatible} with incompatible units` : ''} — not included. Prices are never guessed.</small>}
            {s.kv.profile.food.budgetWeeklySAR ? <small className="muted">Your weekly budget: {formatSAR(s.kv.profile.food.budgetWeeklySAR)}</small> : null}
            <div className="row wrap">
              <button type="button" className="btn small primary" onClick={() => void generateGrocery()}>Add from meal plan</button>
              <button type="button" className="btn small" onClick={() => void store.put('groceries', { id: uid('groc'), name: 'New item', group: 'other', foodId: null, qty: 1, unit: 'piece', price: null, priceQty: 1, priceUnit: 'piece', have: 0, bought: false, weekOf: weekStart, notes: '', deletedAt: null })}>Add item</button>
              <button type="button" className="btn small" onClick={() => downloadFile(`groceries-${weekStart}.csv`, toCsv([['item', 'group', 'qty', 'unit', 'have', 'price_SAR', 'per', 'line_SAR', 'bought'], ...groceries.map((g) => [g.name, g.group, g.qty, g.unit, g.have, g.price, `${g.priceQty} ${g.priceUnit}`, lineCost(g), g.bought ? 'yes' : ''])]), 'text/csv')}>Export CSV</button>
              <button type="button" className="btn small" onClick={() => window.print()}>Print</button>
            </div>
          </div>
          {groceries.length === 0 && <p className="muted">List is empty. Add from your meal plan or add items by hand.</p>}
          {groups.map((grp) => (
            <div key={grp}>
              <h3 className="muted" style={{ margin: '10px 2px 4px', fontSize: '0.85rem', textTransform: 'capitalize' }}>{grp.replace('-', ' & ')}</h3>
              <div className="card list">
                {groceries.filter((g) => g.group === grp).map((g) => (
                  <div key={g.id} className={`list-item ${g.bought ? 'done' : ''}`} style={{ flexWrap: 'wrap' }}>
                    <Tick checked={g.bought} label={`Bought ${g.name}`} onChange={() => updateEntry(g, { bought: !g.bought })} />
                    <div className="main stack-sm">
                      <input type="text" aria-label="Item name" value={g.name} onChange={(e) => updateEntry(g, { name: e.target.value })} />
                      <div className="row wrap" style={{ fontSize: '0.85rem' }}>
                        <label className="row">Qty <input type="number" min={0} step={0.1} value={g.qty} onChange={(e) => updateEntry(g, { qty: Math.max(0, Number(e.target.value) || 0) })} style={{ width: 70 }} /></label>
                        <select aria-label="Unit" value={g.unit} onChange={(e) => updateEntry(g, { unit: e.target.value as Unit })} style={{ width: 84 }}>
                          {(['piece', 'dozen', 'kg', 'g', 'L', 'ml', 'pack', 'can', 'bunch'] as Unit[]).map((u) => <option key={u} value={u}>{u}</option>)}
                        </select>
                        <label className="row">Have <input type="number" min={0} step={0.1} value={g.have} onChange={(e) => updateEntry(g, { have: Math.max(0, Number(e.target.value) || 0) })} style={{ width: 64 }} /></label>
                      </div>
                      <div className="row wrap" style={{ fontSize: '0.85rem' }}>
                        <label className="row">SAR <input type="number" min={0} step={0.25} placeholder="price" value={g.price ?? ''} onChange={(e) => updateEntry(g, { price: e.target.value === '' ? null : Number(e.target.value) })} style={{ width: 80 }} /></label>
                        per
                        <input type="number" min={0.01} step={0.01} aria-label="Price quantity" value={g.priceQty} onChange={(e) => updateEntry(g, { priceQty: Number(e.target.value) || 1 })} style={{ width: 64 }} />
                        <select aria-label="Price unit" value={g.priceUnit} onChange={(e) => updateEntry(g, { priceUnit: e.target.value as Unit })} style={{ width: 84 }}>
                          {(['piece', 'dozen', 'kg', 'g', 'L', 'ml', 'pack', 'can', 'bunch'] as Unit[]).map((u) => <option key={u} value={u}>{u}</option>)}
                        </select>
                        <span className="muted">= {lineCost(g) === null ? (g.price === null ? 'no price' : 'unit mismatch') : formatSAR(lineCost(g)!)}</span>
                      </div>
                      {g.notes && <small className="faint">{g.notes}</small>}
                    </div>
                    <button type="button" className="icon-btn" aria-label={`Remove ${g.name}`} onClick={() => updateEntry(g, { deletedAt: nowIso() })}><Icon name="trash" size={18} /></button>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </>
      )}

      {tab === 'foods' && (
        <div className="card table-scroll">
          <table className="data">
            <thead><tr><th>Food</th><th>Serving</th>{settings.proteinEstimates && <th>Protein g</th>}{settings.energyEstimates && <th>kcal</th>}</tr></thead>
            <tbody>
              {FOODS.map((f) => (
                <tr key={f.id}>
                  <td>{f.name}<br /><small className="faint">{f.state} · {f.confidence}{f.note ? ` · ${f.note}` : ''}</small></td>
                  <td>{f.serving}</td>
                  {settings.proteinEstimates && <td>{f.proteinG[0]}–{f.proteinG[1]}</td>}
                  {settings.energyEstimates && <td>{f.energyKcal[0]}–{f.energyKcal[1]}</td>}
                </tr>
              ))}
            </tbody>
          </table>
          <small className="faint">{FOODS[0].source}. Brands and preparation vary. Turn on estimates under Today if you want to see the numbers.</small>
        </div>
      )}

      {tab === 'prep' && (
        <div className="stack-sm">
          <div className="card warn stack-sm">
            <strong>Food safety basics</strong>
            <ul style={{ margin: 0, paddingLeft: 18 }}>
              <li>Don’t wash raw chicken or liver — it splashes bacteria around. Cooking kills them.</li>
              <li>Keep raw poultry separate; wash boards, knives and hands after handling.</li>
              <li>Cook poultry, including liver and gizzards, to 74 °C / 165 °F, checked with a food thermometer.</li>
              <li>Refrigerate leftovers within 2 hours. Freeze large packs in small portions; thaw in the fridge.</li>
            </ul>
          </div>
          {PREP_CARDS.map((p) => (
            <details key={p.id} className="card">
              <summary style={{ minHeight: 44, display: 'flex', alignItems: 'center', cursor: 'pointer' }}><strong>{p.title}</strong>&nbsp;<span className="muted">· {p.minutes}</span></summary>
              <ol style={{ paddingLeft: 18 }}>{p.steps.map((x) => <li key={x}>{x}</li>)}</ol>
              <ul className="muted" style={{ paddingLeft: 18 }}>{p.safety.map((x) => <li key={x}>{x}</li>)}</ul>
            </details>
          ))}
          <SectionTitle title="Sources" />
          <a className="btn small" href="#/settings/evidence">Evidence & Safety</a>
        </div>
      )}
    </div>
  );
}
