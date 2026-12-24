import { useState } from 'react';

/**
 * Small, dependency-free SVG charts. Single series (one validated colour, no
 * legend needed), recessive grid, 4px rounded bar ends anchored to the
 * baseline, 2px gaps, hover/focus tooltips and an always-available data table.
 * Empty data shows a message instead of an empty chart.
 */

export interface Datum {
  label: string;
  value: number | null; // null = not logged (drawn as a gap, never as zero)
  detail?: string;
}

function niceMax(v: number): number {
  if (v <= 0) return 1;
  const p = Math.pow(10, Math.floor(Math.log10(v)));
  const n = v / p;
  return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10) * p;
}

export function BarChart({ data, title, unit, height = 150, maxValue }: { data: Datum[]; title: string; unit: string; height?: number; maxValue?: number }) {
  const [hover, setHover] = useState<number | null>(null);
  const values = data.map((d) => d.value).filter((v): v is number => v !== null);
  if (!values.length) return <p className="muted">No data logged yet for “{title}”. Missing days are left blank, not counted as zero.</p>;
  const W = 320, H = height, padL = 28, padB = 22, padT = 8;
  const max = maxValue ?? niceMax(Math.max(...values));
  const slot = (W - padL) / data.length;
  const bw = Math.max(3, Math.min(28, slot - 2));
  const y = (v: number) => padT + (H - padT - padB) * (1 - v / max);
  const labelEvery = Math.ceil(data.length / 8);
  return (
    <figure style={{ margin: 0, position: 'relative' }}>
      <figcaption className="sr-only">
        {title}, {unit}
      </figcaption>
      <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${title} (${unit}). See the data table below.`}>
        {[0, 0.5, 1].map((f) => (
          <g key={f}>
            <line className="grid" x1={padL} x2={W} y1={y(max * f)} y2={y(max * f)} />
            <text x={padL - 4} y={y(max * f) + 3} textAnchor="end">
              {Math.round(max * f * 10) / 10}
            </text>
          </g>
        ))}
        {data.map((d, i) => {
          const x = padL + i * slot + (slot - bw) / 2;
          const v = d.value;
          const top = v === null ? 0 : y(v);
          const h = v === null ? 0 : H - padB - top;
          const r = Math.min(4, bw / 2, h);
          return (
            <g key={i}>
              {v !== null && v > 0 && (
                <path className="bar" d={`M${x},${H - padB} V${top + r} Q${x},${top} ${x + r},${top} H${x + bw - r} Q${x + bw},${top} ${x + bw},${top + r} V${H - padB} Z`} opacity={hover === null || hover === i ? 1 : 0.55} />
              )}
              <rect
                className="bar-hit"
                x={padL + i * slot}
                y={padT}
                width={slot}
                height={H - padT - padB}
                tabIndex={0}
                aria-label={`${d.label}: ${v === null ? 'not logged' : `${v} ${unit}`}`}
                onMouseEnter={() => setHover(i)}
                onMouseLeave={() => setHover(null)}
                onFocus={() => setHover(i)}
                onBlur={() => setHover(null)}
              />
              {i % labelEvery === 0 && (
                <text x={padL + i * slot + slot / 2} y={H - 6} textAnchor="middle">
                  {d.label}
                </text>
              )}
            </g>
          );
        })}
        <line className="grid" x1={padL} x2={W} y1={H - padB} y2={H - padB} />
      </svg>
      {hover !== null && (
        <div className="chart-tip" style={{ left: `${((padL + hover * slot + slot / 2) / W) * 100}%`, top: `${((data[hover].value === null ? H - padB : y(data[hover].value!)) / H) * 100}%` }}>
          <strong>{data[hover].label}</strong> · {data[hover].value === null ? 'not logged' : `${data[hover].value} ${unit}`}
          {data[hover].detail ? ` · ${data[hover].detail}` : ''}
        </div>
      )}
      <DataTable rows={data.map((d) => [d.label, d.value === null ? 'not logged' : `${d.value} ${unit}`, d.detail ?? ''])} head={['', unit, '']} />
    </figure>
  );
}

export function LineChart({ data, title, unit }: { data: Datum[]; title: string; unit: string }) {
  const [hover, setHover] = useState<number | null>(null);
  const pts = data.map((d, i) => ({ ...d, i })).filter((d) => d.value !== null) as (Datum & { i: number; value: number })[];
  if (pts.length < 2) return <p className="muted">Not enough logged data yet for “{title}” (needs at least 2 entries).</p>;
  const W = 320, H = 150, padL = 32, padB = 22, padT = 10;
  const min = Math.min(...pts.map((p) => p.value)), max = Math.max(...pts.map((p) => p.value));
  const lo = min === max ? min - 1 : min - (max - min) * 0.1, hi = min === max ? max + 1 : max + (max - min) * 0.1;
  const x = (i: number) => padL + ((W - padL - 8) * i) / Math.max(1, data.length - 1);
  const y = (v: number) => padT + (H - padT - padB) * (1 - (v - lo) / (hi - lo));
  const path = pts.map((p, k) => `${k ? 'L' : 'M'}${x(p.i)},${y(p.value)}`).join(' ');
  return (
    <figure style={{ margin: 0, position: 'relative' }}>
      <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${title} (${unit}). See the data table below.`}>
        {[lo, (lo + hi) / 2, hi].map((v) => (
          <g key={v}>
            <line className="grid" x1={padL} x2={W} y1={y(v)} y2={y(v)} />
            <text x={padL - 4} y={y(v) + 3} textAnchor="end">
              {Math.round(v * 10) / 10}
            </text>
          </g>
        ))}
        <path className="line" d={path} />
        {pts.map((p) => (
          <circle key={p.i} className="pt" cx={x(p.i)} cy={y(p.value)} r={hover === p.i ? 6 : 4} tabIndex={0} aria-label={`${p.label}: ${p.value} ${unit}`} onMouseEnter={() => setHover(p.i)} onMouseLeave={() => setHover(null)} onFocus={() => setHover(p.i)} onBlur={() => setHover(null)} />
        ))}
        <text x={x(pts[0].i)} y={H - 6} textAnchor="start">{pts[0].label}</text>
        <text x={x(pts[pts.length - 1].i)} y={H - 6} textAnchor="end">{pts[pts.length - 1].label}</text>
      </svg>
      {hover !== null && data[hover]?.value !== null && (
        <div className="chart-tip" style={{ left: `${(x(hover) / W) * 100}%`, top: `${(y(data[hover].value!) / H) * 100}%` }}>
          <strong>{data[hover].label}</strong> · {data[hover].value} {unit}
        </div>
      )}
      <DataTable rows={pts.map((p) => [p.label, `${p.value} ${unit}`, p.detail ?? ''])} head={['', unit, '']} />
    </figure>
  );
}

export function DataTable({ rows, head }: { rows: (string | number)[][]; head: string[] }) {
  return (
    <details className="table-fallback">
      <summary>Data table</summary>
      <div className="table-scroll">
        <table className="data">
          <thead>
            <tr>{head.map((h, i) => <th key={i}>{h}</th>)}</tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>{r.map((c, j) => <td key={j}>{c}</td>)}</tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}
