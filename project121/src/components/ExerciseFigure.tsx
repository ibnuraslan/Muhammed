/**
 * ExerciseFigure — original animated stick-figure demonstration for an exercise.
 *
 * Inline SVG only (no images, video, GIFs or network). Animates with
 * requestAnimationFrame between authored keyframes using bone-preserving
 * interpolation, and falls back to two still frames when reduced motion is
 * requested (prop or OS setting). Colours come from CSS custom properties so
 * the figure follows the app's light/dark theme.
 */
import { useCallback, useEffect, useMemo, useRef, useState, type JSX } from 'react';
import { POSES } from '../content/exercises/poses';
import type { FigureProp, MotionArrow, Point, Pose, PoseAnimation } from '../content/types';

export interface ExerciseFigureProps {
  exerciseId: string;
  /** When true, or when (prefers-reduced-motion: reduce) matches, show start/end stills instead of animating. */
  reducedMotion?: boolean;
  /** Default true: Play/Pause, Replay and Speed buttons. */
  showControls?: boolean;
  /** Small thumbnail: static start frame, no controls. */
  compact?: boolean;
  /** Accessible name override. */
  label?: string;
}

export function hasPose(id: string): boolean {
  return Object.prototype.hasOwnProperty.call(POSES, id);
}

/* ------------------------------------------------------------------ */
/* Interpolation                                                       */
/* ------------------------------------------------------------------ */

const sub = (a: Point, b: Point): Point => ({ x: a.x - b.x, y: a.y - b.y });
const len = (v: Point) => Math.hypot(v.x, v.y);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerpPt = (a: Point, b: Point, t: number): Point => ({ x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t) });
const easeInOut = (t: number) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

/** Rotate/scale the child's offset from its parent between two frames, re-attached to `parentNow`. */
function polar(pA: Point, cA: Point, pB: Point, cB: Point, t: number, parentNow: Point): Point {
  const va = sub(cA, pA);
  const vb = sub(cB, pB);
  const la = len(va);
  const lb = len(vb);
  if (la < 0.01 || lb < 0.01) {
    const v = lerpPt(va, vb, t);
    return { x: parentNow.x + v.x, y: parentNow.y + v.y };
  }
  const aa = Math.atan2(va.y, va.x);
  let d = Math.atan2(vb.y, vb.x) - aa;
  while (d > Math.PI) d -= 2 * Math.PI;
  while (d < -Math.PI) d += 2 * Math.PI;
  const ang = aa + d * t;
  const l = lerp(la, lb, t);
  return { x: parentNow.x + Math.cos(ang) * l, y: parentNow.y + Math.sin(ang) * l };
}

/** Two-bone IK solving the middle joint; `hint` chooses which side it bends to. */
function solveMid(root: Point, end: Point, l1: number, l2: number, hint: Point): Point {
  const dx = end.x - root.x;
  const dy = end.y - root.y;
  const full = Math.hypot(dx, dy) || 1e-6;
  const d = Math.min(Math.max(full, Math.abs(l1 - l2) + 0.01), l1 + l2);
  const ux = dx / full;
  const uy = dy / full;
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const side = (hint.x - root.x) * uy - (hint.y - root.y) * ux >= 0 ? 1 : -1;
  return { x: root.x + ux * a + uy * h * side, y: root.y + uy * a - ux * h * side };
}

type Chain = [keyof Pose, keyof Pose, keyof Pose];
const LIMBS: Chain[] = [
  ['nearShoulder', 'nearElbow', 'nearHand'],
  ['farShoulder', 'farElbow', 'farHand'],
  ['nearHip', 'nearKnee', 'nearFoot'],
  ['farHip', 'farKnee', 'farFoot'],
];

/**
 * The pelvis pivots about a planted knee (kneeling) or a planted foot on a straight leg
 * (planks, push-ups), so the body swings on an arc instead of cutting a chord that would
 * buckle the legs; otherwise it moves in a straight line.
 */
function interpolateHip(a: Pose, b: Pose, t: number): Point {
  const still = (k: keyof Pose) => len(sub(a[k] as Point, b[k] as Point)) < 1.5;
  if (still('nearKnee') && still('nearFoot')) {
    return polar(a.nearKnee, a.hip, b.nearKnee, b.hip, t, lerpPt(a.nearKnee, b.nearKnee, t));
  }
  if (still('nearFoot') && len(sub(a.hip, a.nearFoot)) > 68 && len(sub(b.hip, b.nearFoot)) > 68) {
    return polar(a.nearFoot, a.hip, b.nearFoot, b.hip, t, lerpPt(a.nearFoot, b.nearFoot, t));
  }
  return lerpPt(a.hip, b.hip, t);
}

/**
 * Interpolate two poses while keeping bones rigid: joints rotate about their
 * parents, and limbs whose hand/foot is planted in both frames are solved with
 * IK so the contact point does not slide.
 */
export function interpolatePose(a: Pose, b: Pose, t: number): Pose {
  if (t <= 0) return a;
  if (t >= 1) return b;
  const out = {} as Record<keyof Pose, Point>;
  out.hip = interpolateHip(a, b, t);
  out.neck = polar(a.hip, a.neck, b.hip, b.neck, t, out.hip);
  out.head = polar(a.neck, a.head, b.neck, b.head, t, out.neck);
  out.nearShoulder = polar(a.neck, a.nearShoulder, b.neck, b.nearShoulder, t, out.neck);
  out.farShoulder = polar(a.neck, a.farShoulder, b.neck, b.farShoulder, t, out.neck);
  out.nearHip = polar(a.hip, a.nearHip, b.hip, b.nearHip, t, out.hip);
  out.farHip = polar(a.hip, a.farHip, b.hip, b.farHip, t, out.hip);
  for (const [r, m, e] of LIMBS) {
    const ra = a[r] as Point;
    const rb = b[r] as Point;
    const ma = a[m] as Point;
    const mb = b[m] as Point;
    const ea = a[e] as Point;
    const eb = b[e] as Point;
    const midP = polar(ra, ma, rb, mb, t, out[r]);
    const endP = polar(ma, ea, mb, eb, t, midP);
    if (len(sub(ea, eb)) < 1.5) {
      const end = lerpPt(ea, eb, t);
      const l1 = lerp(len(sub(ma, ra)), len(sub(mb, rb)), t);
      const l2 = lerp(len(sub(ea, ma)), len(sub(eb, mb)), t);
      out[m] = solveMid(out[r], end, l1, l2, midP);
      out[e] = end;
    } else {
      out[m] = midP;
      out[e] = endP;
    }
  }
  if (a.nearToe && b.nearToe) out.nearToe = polar(a.nearFoot, a.nearToe, b.nearFoot, b.nearToe, t, out.nearFoot);
  if (a.farToe && b.farToe) out.farToe = polar(a.farFoot, a.farToe, b.farFoot, b.farToe, t, out.farFoot);
  return out as Pose;
}

/** Pose at a phase (0..1 of one full repetition). */
export function poseAt(anim: PoseAnimation, phase: number): Pose {
  const k = anim.keyframes;
  if (k.length === 1) return k[0];
  const p = ((phase % 1) + 1) % 1;
  if (anim.loop === 'cycle') {
    const s = p * k.length;
    const i = Math.floor(s) % k.length;
    return interpolatePose(k[i], k[(i + 1) % k.length], easeInOut(s - Math.floor(s)));
  }
  const u = p < 0.5 ? p * 2 : (1 - p) * 2;
  const s = u * (k.length - 1);
  const i = Math.min(Math.floor(s), k.length - 2);
  return interpolatePose(k[i], k[i + 1], easeInOut(s - i));
}

/** Index of the "end" still: the last keyframe for yoyo, the furthest from the start for cycles. */
function endFrameIndex(anim: PoseAnimation): number {
  const k = anim.keyframes;
  if (anim.loop !== 'cycle') return k.length - 1;
  let best = k.length - 1;
  let bestD = -1;
  k.forEach((p, i) => {
    if (i === 0) return;
    let d = 0;
    for (const key of Object.keys(p) as (keyof Pose)[]) {
      const q = k[0][key];
      const v = p[key];
      if (q && v) d += len(sub(v, q));
    }
    if (d > bestD + 0.5) {
      bestD = d;
      best = i;
    }
  });
  return best;
}

/* ------------------------------------------------------------------ */
/* Drawing                                                             */
/* ------------------------------------------------------------------ */

const C = {
  near: 'var(--fig-near, #e6edf3)',
  far: 'var(--fig-far, #7d8b99)',
  prop: 'var(--fig-prop, #3b4a5a)',
  arrow: 'var(--fig-arrow, #2bb3a3)',
  floor: 'var(--fig-floor, #4a5866)',
  text: 'var(--fig-text, #c9d3dc)',
};
const W_LIMB = 5;
const W_TORSO = 6;
const HEAD_R = 9;
const FLOOR_Y = 180;

const f = (n: number) => Math.round(n * 10) / 10;
const pts = (...p: (Point | undefined)[]) =>
  p
    .filter((q): q is Point => !!q)
    .map((q) => `${f(q.x)},${f(q.y)}`)
    .join(' ');

function Limb({ a, b, c, d, color }: { a: Point; b: Point; c: Point; d?: Point; color: string }) {
  return (
    <polyline
      points={pts(a, b, c, d)}
      fill="none"
      stroke={color}
      strokeWidth={W_LIMB}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  );
}

/** Torso: straight line, or (side view) a smooth curve through the shoulder when the spine rounds/arches. */
function torsoPath(p: Pose): string {
  const H = p.hip;
  const N = p.neck;
  const straight = `M${f(H.x)} ${f(H.y)}L${f(N.x)} ${f(N.y)}`;
  if (len(sub(p.nearShoulder, p.farShoulder)) > 4) return straight;
  const S = lerpPt(p.nearShoulder, p.farShoulder, 0.5);
  const hn = sub(N, H);
  const L2 = hn.x * hn.x + hn.y * hn.y;
  if (L2 < 1) return straight;
  const t = ((S.x - H.x) * hn.x + (S.y - H.y) * hn.y) / L2;
  const dev = Math.abs((S.x - H.x) * hn.y - (S.y - H.y) * hn.x) / Math.sqrt(L2);
  if (t < 0.5 || t > 0.98 || dev < 0.3) return straight;
  const k = 2 * t * (1 - t);
  const cx = (S.x - (1 - t) * (1 - t) * H.x - t * t * N.x) / k;
  const cy = (S.y - (1 - t) * (1 - t) * H.y - t * t * N.y) / k;
  return `M${f(H.x)} ${f(H.y)}Q${f(cx)} ${f(cy)} ${f(N.x)} ${f(N.y)}`;
}

function Head({ p }: { p: Pose }) {
  const u0 = sub(p.head, p.neck);
  const l = len(u0) || 1;
  const u = { x: u0.x / l, y: u0.y / l };
  const perp = { x: -u.y, y: u.x };
  const neckEnd = { x: p.head.x - u.x * HEAD_R, y: p.head.y - u.y * HEAD_R };
  const sideView = len(sub(p.nearShoulder, p.farShoulder)) <= 4;
  return (
    <g>
      {l > HEAD_R && (
        <line
          x1={f(p.neck.x)}
          y1={f(p.neck.y)}
          x2={f(neckEnd.x)}
          y2={f(neckEnd.y)}
          stroke={C.near}
          strokeWidth={W_LIMB}
          strokeLinecap="round"
        />
      )}
      <circle cx={f(p.head.x)} cy={f(p.head.y)} r={HEAD_R} fill="none" stroke={C.near} strokeWidth={3} />
      {sideView ? (
        <>
          <circle cx={f(p.head.x + perp.x * 4.2 + u.x * 1.6)} cy={f(p.head.y + perp.y * 4.2 + u.y * 1.6)} r={1.3} fill={C.near} />
          <line
            x1={f(p.head.x + perp.x * 9.5 - u.x * 0.5)}
            y1={f(p.head.y + perp.y * 9.5 - u.y * 0.5)}
            x2={f(p.head.x + perp.x * 11.8 - u.x * 1.6)}
            y2={f(p.head.y + perp.y * 11.8 - u.y * 1.6)}
            stroke={C.near}
            strokeWidth={2.2}
            strokeLinecap="round"
          />
        </>
      ) : (
        <>
          <circle cx={f(p.head.x + perp.x * 3.3 + u.x * 1.2)} cy={f(p.head.y + perp.y * 3.3 + u.y * 1.2)} r={1.2} fill={C.near} />
          <circle cx={f(p.head.x - perp.x * 3.3 + u.x * 1.2)} cy={f(p.head.y - perp.y * 3.3 + u.y * 1.2)} r={1.2} fill={C.near} />
        </>
      )}
    </g>
  );
}

/** Direction the figure faces in side view (+1 right, -1 left), from the toes. */
function facing(p: Pose): 1 | -1 {
  if (p.nearToe) return p.nearToe.x >= p.nearFoot.x ? 1 : -1;
  return 1;
}

function StaticProp({ prop, view, pose }: { prop: FigureProp; view: 'side' | 'front'; pose: Pose }) {
  const r = prop.rect;
  if (!r) return null;
  const common = { fill: C.prop, stroke: C.prop };
  switch (prop.kind) {
    case 'wall':
      return <rect x={r.x} y={r.y} width={r.w} height={r.h} {...common} fillOpacity={r.w > 30 ? 0.22 : 0.55} strokeWidth={1.5} />;
    case 'mat':
      return <rect x={r.x} y={r.y} width={r.w} height={r.h} rx={2} {...common} fillOpacity={r.h > 20 ? 0.18 : 0.6} strokeWidth={1} />;
    case 'step':
      return <rect x={r.x} y={r.y} width={r.w} height={r.h} rx={1.5} {...common} fillOpacity={0.6} strokeWidth={1.5} />;
    case 'table': {
      const bottom = r.y + r.h;
      return (
        <g stroke={C.prop} strokeWidth={3} strokeLinecap="round">
          <rect x={r.x} y={r.y} width={r.w} height={5} rx={1} fill={C.prop} strokeWidth={1} />
          <line x1={r.x + 5} y1={r.y + 5} x2={r.x + 5} y2={bottom} />
          <line x1={r.x + r.w - 5} y1={r.y + 5} x2={r.x + r.w - 5} y2={bottom} />
        </g>
      );
    }
    case 'chair': {
      const bottom = r.y + r.h;
      if (view === 'front') {
        return (
          <g stroke={C.prop} strokeWidth={3} strokeLinecap="round">
            <rect x={r.x + 6} y={r.y - 46} width={r.w - 12} height={46} rx={3} fill={C.prop} fillOpacity={0.25} strokeWidth={2} />
            <rect x={r.x} y={r.y} width={r.w} height={5} rx={1} fill={C.prop} strokeWidth={1} />
            <line x1={r.x + 4} y1={r.y + 5} x2={r.x + 4} y2={bottom} />
            <line x1={r.x + r.w - 4} y1={r.y + 5} x2={r.x + r.w - 4} y2={bottom} />
          </g>
        );
      }
      // Backrest on the edge nearest the hips when sitting, otherwise on the far edge.
      const hx = pose.hip.x;
      const seated = hx >= r.x && hx <= r.x + r.w;
      const nearLeft = Math.abs(hx - r.x) < Math.abs(hx - (r.x + r.w));
      const backX = seated ? (nearLeft ? r.x + 2 : r.x + r.w - 2) : nearLeft ? r.x + r.w - 2 : r.x + 2;
      return (
        <g stroke={C.prop} strokeWidth={3} strokeLinecap="round">
          <line x1={backX} y1={r.y} x2={backX} y2={r.y - 40} />
          <rect x={r.x} y={r.y} width={r.w} height={5} rx={1} fill={C.prop} strokeWidth={1} />
          <line x1={r.x + 3} y1={r.y + 5} x2={r.x + 3} y2={bottom} />
          <line x1={r.x + r.w - 3} y1={r.y + 5} x2={r.x + r.w - 3} y2={bottom} />
        </g>
      );
    }
    default:
      return null;
  }
}

function Backpack({ cx, top, angle = 0 }: { cx: number; top: number; angle?: number }) {
  return (
    <g transform={`rotate(${f(angle)} ${f(cx)} ${f(top)})`}>
      <rect x={f(cx - 8)} y={f(top)} width={16} height={20} rx={4} fill={C.prop} stroke={C.far} strokeWidth={1.5} />
      <rect x={f(cx - 5)} y={f(top + 11)} width={10} height={6} rx={1.5} fill="none" stroke={C.far} strokeWidth={1.2} />
      <path d={`M${f(cx - 4)} ${f(top)}Q${f(cx)} ${f(top - 5)} ${f(cx + 4)} ${f(top)}`} fill="none" stroke={C.far} strokeWidth={1.5} />
    </g>
  );
}

function Bottle({ hand, elbow }: { hand: Point; elbow: Point }) {
  // Held across the fist: perpendicular to the forearm.
  const fa = sub(hand, elbow);
  const ang = (Math.atan2(fa.y, fa.x) * 180) / Math.PI;
  return (
    <g transform={`translate(${f(hand.x)} ${f(hand.y)}) rotate(${f(ang)})`}>
      <rect x={-3} y={-8} width={6} height={16} rx={2.5} fill={C.arrow} fillOpacity={0.35} stroke={C.arrow} strokeWidth={1.2} />
      <rect x={-1.6} y={-10.5} width={3.2} height={2.6} rx={0.8} fill={C.arrow} />
    </g>
  );
}

function HandProps({ props, p }: { props: FigureProp[]; p: Pose }) {
  return (
    <>
      {props.map((prop, i) => {
        if (prop.kind === 'backpack') {
          if (prop.attach === 'back') {
            const hn = sub(p.neck, p.hip);
            const l = len(hn) || 1;
            const t = { x: hn.x / l, y: hn.y / l };
            const dirSign = facing(p);
            const back = { x: t.y * dirSign, y: -t.x * dirSign };
            const c = lerpPt(p.hip, p.neck, 0.6);
            const cx = c.x + back.x * 9;
            const cy = c.y + back.y * 9;
            const ang = (Math.atan2(t.y, t.x) * 180) / Math.PI + 90;
            return (
              <g key={i} transform={`rotate(${f(ang)} ${f(cx)} ${f(cy)})`}>
                <rect x={f(cx - 7)} y={f(cy - 12)} width={14} height={24} rx={4} fill={C.prop} stroke={C.far} strokeWidth={1.5} />
              </g>
            );
          }
          const hand =
            prop.attach === 'farHand' ? p.farHand : prop.attach === 'bothHands' ? lerpPt(p.nearHand, p.farHand, 0.5) : p.nearHand;
          return <Backpack key={i} cx={hand.x} top={hand.y - 1} />;
        }
        if (prop.kind === 'bottle') {
          const which = prop.attach ?? 'nearHand';
          return (
            <g key={i}>
              {(which === 'farHand' || which === 'bothHands') && <Bottle hand={p.farHand} elbow={p.farElbow} />}
              {(which === 'nearHand' || which === 'bothHands') && <Bottle hand={p.nearHand} elbow={p.nearElbow} />}
            </g>
          );
        }
        return null;
      })}
    </>
  );
}

function Arrow({ a }: { a: MotionArrow }) {
  const d = sub(a.to, a.from);
  const l = len(d) || 1;
  const u = { x: d.x / l, y: d.y / l };
  const n = { x: -u.y, y: u.x };
  const tip = a.to;
  const base = { x: tip.x - u.x * 6, y: tip.y - u.y * 6 };
  const head = `${f(tip.x)},${f(tip.y)} ${f(base.x + n.x * 3.6)},${f(base.y + n.y * 3.6)} ${f(base.x - n.x * 3.6)},${f(base.y - n.y * 3.6)}`;
  // Label beside the arrow's midpoint, on its upper/left side.
  const side = n.y > 0.01 || (Math.abs(n.y) <= 0.01 && n.x < 0) ? -1 : 1;
  const mid = lerpPt(a.from, a.to, 0.5);
  const vertical = Math.abs(u.y) > 0.7;
  const textW = (a.label?.length ?? 0) * 4.9;
  // Horizontal arrows drawn below the floor line get their label underneath.
  const below = !vertical && mid.y > 181;
  const ly = Math.min(Math.max(vertical ? mid.y + 3 : below ? mid.y + 9 : mid.y + n.y * side * 7 + 2.5, 9), 198);
  // Vertical arrows: label beside the shaft on whichever side has room; others: centred above/beside.
  let preferredLeft: number;
  if (vertical) {
    const rightFits = mid.x + 5 + textW <= 198;
    const leftFits = mid.x - 5 - textW >= 2;
    const useRight = mid.x > 100 ? rightFits || !leftFits : !leftFits && rightFits;
    preferredLeft = useRight ? mid.x + 5 : mid.x - 5 - textW;
  } else {
    preferredLeft = mid.x + n.x * side * 7 - textW / 2;
  }
  const lx = Math.min(Math.max(preferredLeft, 2), 198 - textW);
  const anchor = 'start';
  return (
    <g>
      <line x1={f(a.from.x)} y1={f(a.from.y)} x2={f(base.x)} y2={f(base.y)} stroke={C.arrow} strokeWidth={2.2} strokeLinecap="round" />
      <polygon points={head} fill={C.arrow} />
      {a.label && (
        <text x={f(lx)} y={f(ly)} textAnchor={anchor} fontSize={8} fill={C.text} className="exfig-label">
          {a.label}
        </text>
      )}
    </g>
  );
}

interface FrameProps {
  anim: PoseAnimation;
  pose: Pose;
  label: string;
  showArrows?: boolean;
  className?: string;
}

/** One rendered frame of a pose animation. */
export function FigureFrame({ anim, pose: p, label, showArrows = true, className }: FrameProps): JSX.Element {
  const props = anim.props ?? [];
  const staticProps = props.filter((q) => q.kind !== 'backpack' && q.kind !== 'bottle');
  const first = anim.keyframes[0];
  return (
    <svg viewBox="0 0 200 200" role="img" aria-label={label} className={className ?? 'exfig-svg'} focusable="false">
      <line x1={4} y1={FLOOR_Y} x2={196} y2={FLOOR_Y} stroke={C.floor} strokeWidth={2} strokeLinecap="round" />
      {staticProps.map((q, i) => (
        <StaticProp key={i} prop={q} view={anim.view} pose={first} />
      ))}
      {/* far side first, lighter */}
      <Limb a={p.farShoulder} b={p.farElbow} c={p.farHand} color={C.far} />
      <Limb a={p.farHip} b={p.farKnee} c={p.farFoot} d={p.farToe} color={C.far} />
      {anim.view === 'front' || len(sub(p.nearShoulder, p.farShoulder)) > 4 ? (
        <>
          <line
            x1={f(p.nearShoulder.x)}
            y1={f(p.nearShoulder.y)}
            x2={f(p.farShoulder.x)}
            y2={f(p.farShoulder.y)}
            stroke={C.near}
            strokeWidth={W_LIMB}
            strokeLinecap="round"
          />
          <line x1={f(p.nearHip.x)} y1={f(p.nearHip.y)} x2={f(p.farHip.x)} y2={f(p.farHip.y)} stroke={C.near} strokeWidth={W_LIMB} strokeLinecap="round" />
        </>
      ) : null}
      <path d={torsoPath(p)} fill="none" stroke={C.near} strokeWidth={W_TORSO} strokeLinecap="round" />
      <Head p={p} />
      <Limb a={p.nearHip} b={p.nearKnee} c={p.nearFoot} d={p.nearToe} color={C.near} />
      <Limb a={p.nearShoulder} b={p.nearElbow} c={p.nearHand} color={C.near} />
      <HandProps props={props} p={p} />
      {showArrows && (anim.arrows ?? []).map((a, i) => <Arrow key={i} a={a} />)}
    </svg>
  );
}

/* ------------------------------------------------------------------ */
/* Component                                                           */
/* ------------------------------------------------------------------ */

const CSS = `
.exfig{width:100%;max-width:100%;box-sizing:border-box;color:inherit}
.exfig-svg{display:block;width:100%;height:auto;max-width:360px;margin:0 auto;overflow:visible}
.exfig-compact .exfig-svg{max-width:100%}
.exfig-stills{display:flex;gap:8px;width:100%}
.exfig-still{flex:1 1 0;min-width:0;margin:0;display:flex;flex-direction:column;align-items:center}
.exfig-still figcaption{font-size:.8rem;line-height:1.25;text-align:center;margin-top:4px;color:var(--fig-text,#c9d3dc)}
.exfig-controls{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:8px}
.exfig-btn{min-width:44px;min-height:44px;padding:0 14px;border-radius:10px;border:1px solid var(--fig-prop,#3b4a5a);background:transparent;color:var(--fig-text,#c9d3dc);font:inherit;font-size:.9rem;cursor:pointer;touch-action:manipulation}
.exfig-btn:focus-visible{outline:2px solid var(--fig-arrow,#2bb3a3);outline-offset:2px}
.exfig-btn[aria-pressed="true"]{border-color:var(--fig-arrow,#2bb3a3)}
.exfig-missing{border:1px dashed var(--fig-floor,#4a5866);border-radius:10px;padding:16px;text-align:center;color:var(--fig-text,#c9d3dc);font-size:.9rem}
.exfig-label{font-family:system-ui,sans-serif}
`;

function usePrefersReducedMotion(): boolean {
  const query = '(prefers-reduced-motion: reduce)';
  const [reduced, setReduced] = useState<boolean>(() =>
    typeof window !== 'undefined' && typeof window.matchMedia === 'function' ? window.matchMedia(query).matches : false,
  );
  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return;
    const mq = window.matchMedia(query);
    const onChange = () => setReduced(mq.matches);
    onChange();
    mq.addEventListener?.('change', onChange);
    return () => mq.removeEventListener?.('change', onChange);
  }, []);
  return reduced;
}

function useDocumentHidden(): boolean {
  const [hidden, setHidden] = useState<boolean>(() => typeof document !== 'undefined' && document.visibilityState === 'hidden');
  useEffect(() => {
    if (typeof document === 'undefined') return;
    const onChange = () => setHidden(document.visibilityState === 'hidden');
    document.addEventListener('visibilitychange', onChange);
    return () => document.removeEventListener('visibilitychange', onChange);
  }, []);
  return hidden;
}

function Styles() {
  return (
    <style href="exfig-styles" precedence="default">
      {CSS}
    </style>
  );
}

export default function ExerciseFigure({
  exerciseId,
  reducedMotion = false,
  showControls = true,
  compact = false,
  label,
}: ExerciseFigureProps): JSX.Element {
  const anim: PoseAnimation | undefined = hasPose(exerciseId) ? POSES[exerciseId] : undefined;
  const prefersReduced = usePrefersReducedMotion();
  const hidden = useDocumentHidden();
  const stills = reducedMotion || prefersReduced;
  const animating = !!anim && !stills && !compact;

  const [playing, setPlaying] = useState(true);
  const [speed, setSpeed] = useState<1 | 0.5>(1);
  const [phase, setPhase] = useState(0);
  const phaseRef = useRef(0);

  // Restart from the first frame when the exercise changes.
  useEffect(() => {
    phaseRef.current = 0;
    setPhase(0);
    setPlaying(true);
  }, [exerciseId]);

  const cycleSec = anim?.cycleSec ?? 1;
  useEffect(() => {
    if (!animating || !playing || hidden) return;
    let raf = 0;
    let last: number | null = null;
    const tick = (now: number) => {
      if (last !== null) {
        const dt = Math.min(now - last, 100);
        phaseRef.current = (phaseRef.current + (dt * speed) / (cycleSec * 1000)) % 1;
        setPhase(phaseRef.current);
      }
      last = now;
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [animating, playing, hidden, speed, cycleSec]);

  const replay = useCallback(() => {
    phaseRef.current = 0;
    setPhase(0);
    setPlaying(true);
  }, []);

  const pose = useMemo(() => (anim ? poseAt(anim, animating ? phase : 0) : undefined), [anim, animating, phase]);

  if (!anim || !pose) {
    return (
      <div className="exfig exfig-missing-wrap">
        <Styles />
        <div className="exfig-missing" role="note">
          Illustration not available — follow the written steps.
        </div>
      </div>
    );
  }

  const name = label ?? anim.description;

  if (compact) {
    return (
      <div className="exfig exfig-compact">
        <Styles />
        <FigureFrame anim={anim} pose={anim.keyframes[0]} label={name} showArrows={false} />
      </div>
    );
  }

  if (stills) {
    const endIdx = endFrameIndex(anim);
    return (
      <div className="exfig exfig-stills-wrap" role="group" aria-label={name}>
        <Styles />
        <div className="exfig-stills">
          <figure className="exfig-still">
            <FigureFrame anim={anim} pose={anim.keyframes[0]} label={`${name} ${anim.stillLabels[0]}`} />
            <figcaption>{anim.stillLabels[0]}</figcaption>
          </figure>
          <figure className="exfig-still">
            <FigureFrame anim={anim} pose={anim.keyframes[endIdx]} label={`${name} ${anim.stillLabels[1]}`} />
            <figcaption>{anim.stillLabels[1]}</figcaption>
          </figure>
        </div>
      </div>
    );
  }

  return (
    <div className="exfig exfig-animated">
      <Styles />
      <FigureFrame anim={anim} pose={pose} label={name} />
      {showControls && (
        <div className="exfig-controls">
          <button
            type="button"
            className="exfig-btn"
            onClick={() => setPlaying((v) => !v)}
            aria-label={playing ? 'Pause demonstration' : 'Play demonstration'}
          >
            {playing ? 'Pause' : 'Play'}
          </button>
          <button type="button" className="exfig-btn" onClick={replay} aria-label="Replay demonstration from the start">
            Replay
          </button>
          <button
            type="button"
            className="exfig-btn"
            onClick={() => setSpeed((s) => (s === 1 ? 0.5 : 1))}
            aria-label={speed === 1 ? 'Speed 1x, switch to half speed' : 'Speed 0.5x, switch to normal speed'}
            aria-pressed={speed === 0.5}
          >
            {speed === 1 ? '1x' : '0.5x'}
          </button>
        </div>
      )}
    </div>
  );
}
