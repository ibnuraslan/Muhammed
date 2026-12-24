/**
 * Original stick-figure pose animations for every exercise in the library.
 *
 * Poses are authored with a small kinematic helper (forward kinematics from
 * the pelvis plus two-bone IK for planted hands/feet), so every bone keeps a
 * constant length and supported hands/feet land exactly on the floor, wall,
 * table or chair. Coordinates: 200 x 200 viewBox, y down, floor at y = 180.
 *
 * Angle convention used by the helpers (degrees, absolute):
 *   0 = straight down, 90 = forward / screen-right, 180 = up, -90 = back / screen-left.
 *
 * Artwork: original, written for PROJECT 121.
 */
import type { FigureProp, MotionArrow, Point, Pose, PoseAnimation } from '../types';

/* ------------------------------------------------------------------ */
/* Skeleton constants                                                  */
/* ------------------------------------------------------------------ */

export const SEG = {
  torso: 46, // hip (pelvis centre) -> neck
  head: 13, // neck -> head centre
  shoulderDrop: 4, // neck -> shoulder joint, along the torso
  upperArm: 26,
  forearm: 24,
  thigh: 38,
  shin: 38, // knee -> ankle ("foot" point)
  foot: 12, // ankle -> ball of foot ("toe" point)
  shoulderHalf: 13, // front view
  hipHalf: 8, // front view
} as const;

const FLOOR = 180;
/** Ankle height when the foot is flat on the floor. */
const ANKLE = 177;
/** Pelvis height for a tall stance with knees not locked. */
const STAND_Y = ANKLE - 75.8;
/** Height of a hand resting on the floor. */
const HAND_FLOOR = 177.5;

/** IK targets that could not be reached while building poses (should stay empty). */
export const POSE_BUILD_WARNINGS: string[] = [];
let building = '';

/* ------------------------------------------------------------------ */
/* Geometry helpers                                                    */
/* ------------------------------------------------------------------ */

const P = (x: number, y: number): Point => ({ x, y });
const rad = (d: number) => (d * Math.PI) / 180;
const dirv = (deg: number): Point => ({ x: Math.sin(rad(deg)), y: Math.cos(rad(deg)) });
const at = (p: Point, deg: number, len: number): Point => ({
  x: p.x + Math.sin(rad(deg)) * len,
  y: p.y + Math.cos(rad(deg)) * len,
});
const angleTo = (a: Point, b: Point) => (Math.atan2(b.x - a.x, b.y - a.y) * 180) / Math.PI;
const dist = (a: Point, b: Point) => Math.hypot(b.x - a.x, b.y - a.y);
const add = (a: Point, b: Point, k = 1): Point => ({ x: a.x + b.x * k, y: a.y + b.y * k });
const lerpP = (a: Point, b: Point, t: number): Point => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
const round = (p: Point): Point => ({ x: Math.round(p.x * 100) / 100, y: Math.round(p.y * 100) / 100 });

/** Two-bone IK. `bend` = +1 puts the middle joint on the (dy, -dx) side of root->target. */
function ik(root: Point, target: Point, l1: number, l2: number, bend: 1 | -1, label: string): [Point, Point] {
  const dx = target.x - root.x;
  const dy = target.y - root.y;
  const full = Math.hypot(dx, dy) || 1e-6;
  let d = full;
  if (d > l1 + l2) {
    if (d - (l1 + l2) > 0.6) POSE_BUILD_WARNINGS.push(`${building}: ${label} misses target by ${(d - l1 - l2).toFixed(2)}`);
    d = l1 + l2;
  }
  const minD = Math.abs(l1 - l2) + 0.01;
  if (d < minD) d = minD;
  const ux = dx / full;
  const uy = dy / full;
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const mid = P(root.x + ux * a + uy * h * bend, root.y + uy * a - ux * h * bend);
  const end = P(root.x + ux * d, root.y + uy * d);
  return [mid, end];
}

/** Intersections of two circles (both returned; caller picks). */
function circles(c1: Point, r1: number, c2: Point, r2: number): [Point, Point] {
  const d = dist(c1, c2);
  const a = (r1 * r1 - r2 * r2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, r1 * r1 - a * a));
  const ux = (c2.x - c1.x) / d;
  const uy = (c2.y - c1.y) / d;
  const m = P(c1.x + ux * a, c1.y + uy * a);
  return [P(m.x - uy * h, m.y + ux * h), P(m.x + uy * h, m.y - ux * h)];
}
const upper = (pts: [Point, Point]) => (pts[0].y < pts[1].y ? pts[0] : pts[1]);
const lower = (pts: [Point, Point]) => (pts[0].y > pts[1].y ? pts[0] : pts[1]);

/** Scan an angle range from `from` toward `to` and return the first angle where f crosses zero. */
function solve(f: (deg: number) => number, from: number, to: number): number {
  const step = from < to ? 0.25 : -0.25;
  let prev = from;
  let fPrev = f(prev);
  for (let x = from + step; step > 0 ? x <= to : x >= to; x += step) {
    const fx = f(x);
    if (Math.sign(fx) !== Math.sign(fPrev)) {
      let lo = prev;
      let hi = x;
      for (let i = 0; i < 40; i++) {
        const m = (lo + hi) / 2;
        if (Math.sign(f(m)) === Math.sign(f(lo))) lo = m;
        else hi = m;
      }
      return (lo + hi) / 2;
    }
    prev = x;
    fPrev = fx;
  }
  POSE_BUILD_WARNINGS.push(`${building}: solve() found no root between ${from} and ${to}`);
  return to;
}

/* ------------------------------------------------------------------ */
/* Pose builders                                                       */
/* ------------------------------------------------------------------ */

/** A limb: absolute angles of both segments, an IK target, or explicit joint points. */
type Limb = { a: number; b: number } | { to: Point; bend: 1 | -1 } | { mid: Point; end: Point };

function limb(root: Point, spec: Limb, l1: number, l2: number, label: string): [Point, Point] {
  if ('a' in spec) {
    const m = at(root, spec.a, l1);
    return [m, at(m, spec.b, l2)];
  }
  if ('to' in spec) return ik(root, spec.to, l1, l2, spec.bend, label);
  return [spec.mid, spec.end];
}

type Toe = number | Point;
const toePoint = (foot: Point, t: Toe | undefined, def: number): Point =>
  t === undefined ? at(foot, def, SEG.foot) : typeof t === 'number' ? at(foot, t, SEG.foot) : t;

interface SideSpec {
  hip: Point;
  /** Absolute angle hip -> neck (180 = upright). */
  torso: number;
  /** Absolute angle neck -> head centre (defaults to torso). */
  head?: number;
  /** Shoulder elevation along the torso (shrug), units. */
  shrug?: number;
  /** Spine curve: + rounds the back (cat), - arches it (cow). Approx. mid-back offset in units. */
  bow?: number;
  nArm: Limb;
  fArm: Limb;
  nLeg: Limb;
  fLeg: Limb;
  nToe?: Toe;
  fToe?: Toe;
}

/** Side view: figure faces screen-right; near and far joints share the same root points. */
function side(s: SideSpec): Pose {
  const neck = at(s.hip, s.torso, SEG.torso);
  const head = at(neck, s.head ?? s.torso, SEG.head);
  let sh = at(neck, s.torso + 180, SEG.shoulderDrop - (s.shrug ?? 0));
  if (s.bow) {
    const t = dirv(s.torso);
    sh = add(sh, P(t.y, -t.x), s.bow / 3.15);
  }
  const [nE, nH] = limb(sh, s.nArm, SEG.upperArm, SEG.forearm, 'near arm');
  const [fE, fH] = limb(sh, s.fArm, SEG.upperArm, SEG.forearm, 'far arm');
  const [nK, nF] = limb(s.hip, s.nLeg, SEG.thigh, SEG.shin, 'near leg');
  const [fK, fF] = limb(s.hip, s.fLeg, SEG.thigh, SEG.shin, 'far leg');
  return finish({
    head,
    neck,
    hip: s.hip,
    nearShoulder: sh,
    farShoulder: sh,
    nearElbow: nE,
    farElbow: fE,
    nearHand: nH,
    farHand: fH,
    nearHip: s.hip,
    farHip: s.hip,
    nearKnee: nK,
    farKnee: fK,
    nearFoot: nF,
    farFoot: fF,
    nearToe: toePoint(nF, s.nToe, 76),
    farToe: toePoint(fF, s.fToe, 76),
  });
}

interface FrontSpec {
  hip: Point;
  torso?: number;
  head?: number;
  shrugN?: number;
  shrugF?: number;
  /** Extra shoulder width (e.g. shoulders drawn back). */
  widen?: number;
  nArm: Limb;
  fArm: Limb;
  nLeg: Limb;
  fLeg: Limb;
  nToe?: Toe;
  fToe?: Toe;
}

/** Front view (also used for side planks): near = screen-left side of an upright figure. */
function front(s: FrontSpec): Pose {
  const torso = s.torso ?? 180;
  const t = dirv(torso);
  const left = P(t.y, -t.x);
  const neck = at(s.hip, torso, SEG.torso);
  const head = at(neck, s.head ?? torso, SEG.head);
  const half = SEG.shoulderHalf + (s.widen ?? 0);
  const nS = add(add(neck, left, half), t, -(SEG.shoulderDrop - (s.shrugN ?? 0)));
  const fS = add(add(neck, left, -half), t, -(SEG.shoulderDrop - (s.shrugF ?? 0)));
  const nHip = add(s.hip, left, SEG.hipHalf);
  const fHip = add(s.hip, left, -SEG.hipHalf);
  const [nE, nH] = limb(nS, s.nArm, SEG.upperArm, SEG.forearm, 'near arm');
  const [fE, fH] = limb(fS, s.fArm, SEG.upperArm, SEG.forearm, 'far arm');
  const [nK, nF] = limb(nHip, s.nLeg, SEG.thigh, SEG.shin, 'near leg');
  const [fK, fF] = limb(fHip, s.fLeg, SEG.thigh, SEG.shin, 'far leg');
  return finish({
    head,
    neck,
    hip: s.hip,
    nearShoulder: nS,
    farShoulder: fS,
    nearElbow: nE,
    farElbow: fE,
    nearHand: nH,
    farHand: fH,
    nearHip: nHip,
    farHip: fHip,
    nearKnee: nK,
    farKnee: fK,
    nearFoot: nF,
    farFoot: fF,
    nearToe: s.nToe === undefined ? at(nF, -62, 6) : toePoint(nF, s.nToe, -62),
    farToe: s.fToe === undefined ? at(fF, 62, 6) : toePoint(fF, s.fToe, 62),
  });
}

function finish(p: Pose): Pose {
  const out = {} as Record<string, Point>;
  for (const [k, v] of Object.entries(p)) if (v) out[k] = round(v as Point);
  return out as unknown as Pose;
}

function standSide(x: number, o: Partial<SideSpec> = {}): Pose {
  return side({
    hip: P(x, STAND_Y),
    torso: 180,
    nArm: { a: 4, b: 7 },
    fArm: { a: -3, b: 1 },
    nLeg: { to: P(x + 1, ANKLE), bend: 1 },
    fLeg: { to: P(x - 2, ANKLE), bend: 1 },
    ...o,
  });
}

function standFront(x: number, o: Partial<FrontSpec> = {}): Pose {
  return front({
    hip: P(x, STAND_Y),
    nArm: { a: -7, b: -4 },
    fArm: { a: 7, b: 4 },
    nLeg: { to: P(x - 10, ANKLE), bend: -1 },
    fLeg: { to: P(x + 10, ANKLE), bend: 1 },
    ...o,
  });
}

interface AnimOpts {
  cycleSec: number;
  loop?: 'yoyo' | 'cycle';
  stillLabels: [string, string];
  props?: FigureProp[];
  arrows?: MotionArrow[];
  description: string;
}

const POSE_LIST: PoseAnimation[] = [];

function def(exerciseId: string, view: 'side' | 'front', build: () => Pose[], o: AnimOpts): void {
  building = exerciseId;
  const keyframes = build();
  POSE_LIST.push({
    exerciseId,
    view,
    keyframes,
    cycleSec: o.cycleSec,
    loop: o.loop ?? 'yoyo',
    stillLabels: o.stillLabels,
    props: o.props,
    arrows: o.arrows,
    description: o.description,
  });
}

const arrow = (x1: number, y1: number, x2: number, y2: number, label?: string): MotionArrow => ({
  from: P(x1, y1),
  to: P(x2, y2),
  label,
});
const wall = (x: number): FigureProp => ({ kind: 'wall', rect: { x, y: 14, w: 8, h: FLOOR - 14 } });
const MAT: FigureProp = { kind: 'mat', rect: { x: 8, y: 176, w: 184, h: 4 } };
/** Table: rect.y is the top surface, rect.h the height to the floor. */
const TABLE: FigureProp = { kind: 'table', rect: { x: 140, y: 117, w: 56, h: FLOOR - 117 } };
const TABLE_EDGE = P(142.5, 115);

/* ================================================================== */
/* WARM-UP                                                             */
/* ================================================================== */

def(
  'march-in-place',
  'side',
  () => {
    const neutral = standSide(96);
    const nearUp = standSide(96, {
      nLeg: { a: 64, b: 4 },
      nToe: 80,
      nArm: { a: -24, b: -12 },
      fArm: { a: 32, b: 95 },
    });
    const farUp = standSide(96, {
      fLeg: { a: 64, b: 4 },
      fToe: 80,
      nArm: { a: 32, b: 95 },
      fArm: { a: -24, b: -12 },
    });
    return [nearUp, neutral, farUp, neutral];
  },
  {
    cycleSec: 1.8,
    loop: 'cycle',
    stillLabels: ['One knee lifts, opposite arm swings', 'Other knee lifts'],
    arrows: [arrow(150, 150, 150, 122, 'knee up')],
    description:
      'Marching in place: standing tall, one knee lifts to about hip height while the opposite arm swings forward, then the legs alternate.',
  },
);

def(
  'arm-circles',
  'front',
  () => {
    // Hands trace small circles out at shoulder height (elbows stay soft).
    const pts = [0, 1, 2, 3].map((i) => {
      const th = (i * Math.PI) / 2;
      return { dx: Math.sin(th) * 0.6, dy: -Math.cos(th) * 6 };
    });
    return pts.map(({ dx, dy }) =>
      standFront(100, {
        nArm: { to: P(87 - 49 - dx, 59 + dy), bend: 1 },
        fArm: { to: P(113 + 49 + dx, 59 + dy), bend: -1 },
      }),
    );
  },
  {
    cycleSec: 2,
    loop: 'cycle',
    stillLabels: ['Arms out at shoulder height', 'Hands circle up, back and down'],
    arrows: [arrow(30, 46, 30, 32, 'small circles'), arrow(170, 32, 170, 46)],
    description:
      'Arm circles: standing tall with arms straight out to the sides at shoulder height, the hands draw small, controlled circles.',
  },
);

def(
  'shoulder-rolls',
  'front',
  () => {
    const arms = { nArm: { a: -6, b: -3 } as Limb, fArm: { a: 6, b: 3 } as Limb };
    return [
      standFront(100, { ...arms }),
      standFront(100, { ...arms, shrugN: 6, shrugF: 6 }),
      standFront(100, { ...arms, shrugN: 3, shrugF: 3, widen: 2 }),
      standFront(100, { ...arms, shrugN: -2, shrugF: -2, widen: 1 }),
    ];
  },
  {
    cycleSec: 3,
    loop: 'cycle',
    stillLabels: ['Shoulders relaxed', 'Shoulders lift, roll back, then drop'],
    arrows: [arrow(66, 64, 66, 48, 'roll')],
    description:
      'Shoulder rolls: arms hang loose while both shoulders lift toward the ears, roll back and settle down again in a slow circle.',
  },
);

def(
  'hip-hinge-drill',
  'side',
  () => {
    const handsOnHips = (hip: Point, torso: number): Limb => ({ to: add(at(hip, torso, 7), dirv(torso + 90), 2), bend: -1 });
    const feet = { nLeg: { to: P(103, ANKLE), bend: 1 } as Limb, fLeg: { to: P(100, ANKLE), bend: 1 } as Limb };
    const h0 = P(100, STAND_Y);
    const h1 = P(84, 106);
    return [
      side({ hip: h0, torso: 180, nArm: handsOnHips(h0, 180), fArm: handsOnHips(h0, 180), ...feet }),
      side({ hip: h1, torso: 128, head: 124, nArm: handsOnHips(h1, 128), fArm: handsOnHips(h1, 128), ...feet }),
    ];
  },
  {
    cycleSec: 3.2,
    stillLabels: ['Start: tall, hands on hips', 'End: hips back, back flat'],
    arrows: [arrow(70, 96, 50, 96, 'hips back')],
    description:
      'Hip hinge drill: hands on hips, knees soft, the hips push straight back so the chest tips forward with a flat back, then stand tall again.',
  },
);

def(
  'warmup-squat',
  'side',
  () => {
    const feet = { nLeg: { to: P(101, ANKLE), bend: 1 } as Limb, fLeg: { to: P(98, ANKLE), bend: 1 } as Limb };
    return [
      standSide(100, { ...feet }),
      side({ hip: P(86, 124), torso: 158, nArm: { a: 92, b: 92 }, fArm: { a: 88, b: 88 }, ...feet }),
    ];
  },
  {
    cycleSec: 2.6,
    stillLabels: ['Start: standing tall', 'End: easy half squat, arms forward'],
    arrows: [arrow(66, 110, 66, 132, 'sit back')],
    description:
      'Warm-up squat: from standing, the hips sit back and down into a comfortable half squat while the arms reach forward for balance, then stand up.',
  },
);

/* ================================================================== */
/* PUSH                                                                */
/* ================================================================== */

/** Shoulder on a straight body line pivoting at `pivot` (ankle: 118 units, knee: 80 units). */
const lineShoulder = (pivot: Point, len: number) => (deg: number) => at(pivot, deg, len);

def(
  'wall-pushup',
  'side',
  () => {
    const A = P(62, ANKLE);
    const H = P(148.5, 72);
    const sh = lineShoulder(A, 118);
    const top = solve((d) => dist(sh(d), H) - 48, 180, 120);
    const bot = solve((d) => dist(sh(d), H) - 25, 180, 110);
    return [top, bot].map((th) =>
      side({
        hip: at(A, th, 76),
        torso: th,
        nArm: { to: H, bend: -1 },
        fArm: { to: P(H.x, H.y + 2), bend: -1 },
        nLeg: { to: A, bend: 1 },
        fLeg: { to: P(A.x + 1, A.y - 0.8), bend: 1 },
      }),
    );
  },
  {
    cycleSec: 2.8,
    props: [wall(150)],
    stillLabels: ['Start: arms straight, body in one line', 'End: chest close to the wall'],
    arrows: [arrow(100, 40, 80, 48, 'push away')],
    description:
      'Wall push-up: hands on the wall at shoulder height, body straight from head to heels; bend the elbows to bring the chest toward the wall, then push back.',
  },
);

function inclinePush(A: Point, H: Point, bottomGap: number): Pose[] {
  const sh = lineShoulder(A, 118);
  const top = solve((d) => dist(sh(d), H) - 49.4, 160, 90);
  const bot = solve((d) => dist(sh(d), H) - bottomGap, 160, 85);
  return [top, bot].map((th) =>
    side({
      hip: at(A, th, 76),
      torso: th,
      nArm: { to: H, bend: -1 },
      fArm: { to: P(H.x - 1, H.y), bend: -1 },
      nLeg: { to: A, bend: 1 },
      fLeg: { to: P(A.x + 1.2, A.y - 0.6), bend: 1 },
      nToe: P(A.x + 6, FLOOR),
      fToe: P(A.x + 4.5, FLOOR),
    }),
  );
}

def('incline-pushup', 'side', () => inclinePush(P(40, 172), TABLE_EDGE, 19), {
  cycleSec: 2.8,
  props: [TABLE],
  stillLabels: ['Start: hands on table edge, arms straight', 'End: chest lowered toward the edge'],
  arrows: [arrow(96, 24, 96, 46, 'lower')],
  description:
    'Incline push-up: hands on a sturdy table edge, body in a straight line on the balls of the feet; lower the chest toward the edge and press back up.',
});

def(
  'knee-pushup',
  'side',
  () => {
    const K = P(64, 174.5);
    const F = at(K, -106, 38);
    const H = P(132, HAND_FLOOR);
    const sh = lineShoulder(K, 80);
    const top = solve((d) => dist(sh(d), H) - 49.4, 160, 90);
    const bot = solve((d) => dist(sh(d), H) - 17, 160, 85);
    return [top, bot].map((th) =>
      side({
        hip: at(K, th, 38),
        torso: th,
        nArm: { to: H, bend: -1 },
        fArm: { to: P(H.x - 2, H.y), bend: -1 },
        nLeg: { mid: K, end: F },
        fLeg: { mid: P(K.x - 0.5, K.y), end: at(P(K.x - 0.5, K.y), -112, 38) },
        nToe: -60,
        fToe: -64,
      }),
    );
  },
  {
    cycleSec: 2.8,
    props: [MAT],
    stillLabels: ['Start: on knees, straight line knees to head', 'End: chest lowered near the floor'],
    arrows: [arrow(118, 92, 118, 116, 'lower')],
    description:
      'Knee push-up: knees on a mat, hands under the shoulders, straight line from knees to head; lower the chest toward the floor and push back up.',
  },
);

def(
  'pushup',
  'side',
  () => {
    const A = P(30, 172);
    const H = P(146, HAND_FLOOR);
    const sh = lineShoulder(A, 118);
    const top = solve((d) => dist(sh(d), H) - 49.4, 140, 90);
    const bot = solve((d) => dist(sh(d), H) - 17, 140, 85);
    return [top, bot].map((th) =>
      side({
        hip: at(A, th, 76),
        torso: th,
        nArm: { to: H, bend: -1 },
        fArm: { to: P(H.x - 2, H.y), bend: -1 },
        nLeg: { to: A, bend: 1 },
        fLeg: { to: P(A.x + 1.2, A.y - 0.6), bend: 1 },
        nToe: P(A.x + 6, FLOOR),
        fToe: P(A.x + 4.5, FLOOR),
      }),
    );
  },
  {
    cycleSec: 2.8,
    props: [MAT],
    stillLabels: ['Start: arms straight, body like a plank', 'End: chest just above the floor'],
    arrows: [arrow(128, 92, 128, 116, 'lower')],
    description:
      'Push-up: hands under the shoulders, body straight from head to heels on the balls of the feet; lower the chest close to the floor and press back up.',
  },
);

def('close-grip-incline-pushup', 'side', () => inclinePush(P(52, 172), P(141.5, 115), 14), {
  cycleSec: 2.8,
  props: [TABLE],
  stillLabels: ['Start: hands close together on the edge', 'End: elbows brush the ribs'],
  arrows: [arrow(100, 40, 100, 62, 'elbows in')],
  description:
    'Close-grip incline push-up: hands shoulder-width or closer on a table edge; elbows stay tucked along the ribs as the chest lowers, then press up.',
});

def(
  'pike-pushup',
  'side',
  () => {
    const A = P(58, 172);
    const H = P(132, HAND_FLOOR);
    const onLegCircle = (x: number) => P(x, A.y - Math.sqrt(75.4 ** 2 - (x - A.x) ** 2));
    const hipTop = onLegCircle(90);
    const thTop = solve((d) => dist(at(hipTop, d, SEG.torso - SEG.shoulderDrop), H) - 49.3, angleTo(hipTop, H), 0);
    const hipBot = onLegCircle(100);
    const thBot = solve((d) => at(hipBot, d, SEG.torso + SEG.head).x - (H.x + 3), 0, 90);
    return [
      [hipTop, thTop],
      [hipBot, thBot],
    ].map(([hip, th]) =>
      side({
        hip: hip as Point,
        torso: th as number,
        nArm: { to: H, bend: -1 },
        fArm: { to: P(H.x - 2, H.y), bend: -1 },
        nLeg: { to: A, bend: 1 },
        fLeg: { to: P(A.x + 1.2, A.y - 0.6), bend: 1 },
        nToe: P(A.x + 6, FLOOR),
        fToe: P(A.x + 4.5, FLOOR),
      }),
    );
  },
  {
    cycleSec: 3,
    props: [MAT],
    stillLabels: ['Start: hips high, upside-down V', 'End: head lowers in front of hands'],
    arrows: [arrow(172, 108, 172, 132, 'head down')],
    description:
      'Pike push-up: hips lifted high in an upside-down V; bend the elbows to lower the top of the head toward the floor just in front of the hands, then press back.',
  },
);

/* ================================================================== */
/* PULL                                                                */
/* ================================================================== */

def(
  'backpack-row-supported',
  'side',
  () => {
    const hip = P(84, 104);
    const torso = 101;
    const sh = at(hip, torso, SEG.torso - SEG.shoulderDrop);
    const base = {
      hip,
      torso,
      head: 106,
      fArm: { to: P(146, 138.5), bend: -1 } as Limb,
      nLeg: { to: P(94, ANKLE), bend: 1 } as Limb,
      fLeg: { to: P(98, ANKLE), bend: 1 } as Limb,
    };
    return [
      side({ ...base, nArm: { to: P(sh.x + 1.5, sh.y + 49), bend: -1 } }),
      side({ ...base, nArm: { to: P(sh.x - 22, sh.y + 12), bend: -1 } }),
    ];
  },
  {
    cycleSec: 2.8,
    props: [
      { kind: 'chair', rect: { x: 134, y: 140, w: 40, h: FLOOR - 140 } },
      { kind: 'backpack', attach: 'nearHand' },
    ],
    stillLabels: ['Start: arm long, back flat, hand braced on chair', 'End: elbow drives back, pack to hip'],
    arrows: [arrow(152, 124, 152, 100, 'pull')],
    description:
      'Supported one-arm backpack row: one hand braced on a chair seat, back flat and long; the other hand pulls the backpack up toward the hip, elbow travelling back, then lowers it.',
  },
);

def(
  'backpack-row-bent',
  'side',
  () => {
    const hip = P(80, 112);
    const torso = 122;
    const sh = at(hip, torso, SEG.torso - SEG.shoulderDrop);
    const ribs = add(at(hip, torso, 17), dirv(torso - 90), 7);
    const base = {
      hip,
      torso,
      head: 126,
      nLeg: { to: P(100, ANKLE), bend: 1 } as Limb,
      fLeg: { to: P(97, ANKLE), bend: 1 } as Limb,
    };
    return [
      side({ ...base, nArm: { to: P(sh.x + 1, sh.y + 49), bend: -1 }, fArm: { to: P(sh.x - 1, sh.y + 49), bend: -1 } }),
      side({ ...base, nArm: { to: ribs, bend: -1 }, fArm: { to: P(ribs.x - 2, ribs.y), bend: -1 } }),
    ];
  },
  {
    cycleSec: 2.8,
    props: [{ kind: 'backpack', attach: 'bothHands' }],
    stillLabels: ['Start: hinged, flat back, arms long', 'End: pack pulled to lower ribs'],
    arrows: [arrow(132, 140, 126, 116, 'pull')],
    description:
      'Bent-over backpack row: hinged at the hips with a flat back and soft knees, both hands pull the backpack up to the lower ribs, then lower it with control.',
  },
);

def(
  'bottle-reverse-fly',
  'side',
  () => {
    const hip = P(82, 111);
    const torso = 118;
    const sh = at(hip, torso, SEG.torso - SEG.shoulderDrop);
    const base = {
      hip,
      torso,
      head: 122,
      nLeg: { to: P(100, ANKLE), bend: 1 } as Limb,
      fLeg: { to: P(97, ANKLE), bend: 1 } as Limb,
    };
    // End frame: arms swing out to the sides toward shoulder height. Seen from the side the
    // arms point toward / away from the viewer, so they are drawn foreshortened on purpose.
    return [
      side({ ...base, nArm: { to: P(sh.x + 3, sh.y + 48.5), bend: 1 }, fArm: { to: P(sh.x + 1, sh.y + 48.5), bend: 1 } }),
      side({
        ...base,
        nArm: { mid: P(sh.x + 2, sh.y + 13), end: P(sh.x + 4, sh.y + 25) },
        fArm: { mid: P(sh.x + 1, sh.y + 12), end: P(sh.x + 2, sh.y + 23) },
      }),
    ];
  },
  {
    cycleSec: 3,
    props: [{ kind: 'bottle', attach: 'bothHands' }],
    stillLabels: ['Start: hinged, bottles below shoulders', 'End: arms open wide to the sides'],
    arrows: [arrow(30, 160, 30, 136, 'out wide')],
    description:
      'Bottle reverse fly: hinged forward with a flat back and soft knees, the arms lift out to the sides with a slight elbow bend until level with the back, squeezing the shoulder blades, then lower.',
  },
);

def(
  'prone-ytw',
  'side',
  () => {
    const hip = P(80, 171);
    const base = {
      hip,
      torso: 90,
      head: 94,
      nLeg: { to: P(4.5, 173), bend: -1 } as Limb,
      fLeg: { to: P(5.5, 172.5), bend: -1 } as Limb,
      nToe: P(1, 179.5),
      fToe: P(2, 179),
    };
    return [
      side({ ...base, nArm: { a: 97, b: 97 }, fArm: { a: 96, b: 96 } }),
      side({ ...base, nArm: { a: -103, b: 104 }, fArm: { a: -102, b: 103 } }),
    ];
  },
  {
    cycleSec: 3.4,
    props: [MAT],
    stillLabels: ['Y: arms overhead, lifted slightly', 'W: elbows pull down toward ribs'],
    arrows: [arrow(150, 150, 150, 136, 'lift slightly')],
    description:
      'Prone Y-T-W: lying face down, forehead hovering, the arms lift a few centimetres in a Y overhead, then out to a T, then elbows bend and draw down into a W, squeezing the shoulder blades.',
  },
);

/* ================================================================== */
/* SHOULDERS & ARMS                                                    */
/* ================================================================== */

def(
  'bottle-lateral-raise',
  'front',
  () => [
    standFront(100, { nArm: { a: -9, b: -11 }, fArm: { a: 9, b: 11 } }),
    standFront(100, { nArm: { a: -84, b: -80 }, fArm: { a: 84, b: 80 } }),
  ],
  {
    cycleSec: 3,
    props: [{ kind: 'bottle', attach: 'bothHands' }],
    stillLabels: ['Start: bottles at your sides', 'End: arms out to shoulder height'],
    arrows: [arrow(52, 112, 38, 86, 'raise'), arrow(148, 112, 162, 86)],
    description:
      'Bottle lateral raise: standing tall with a bottle in each hand, the arms lift out to the sides with soft elbows until level with the shoulders, then lower slowly.',
  },
);

def(
  'bottle-curl',
  'side',
  () => [
    standSide(98, { nArm: { a: 2, b: 6 }, fArm: { a: -2, b: 3 } }),
    standSide(98, { nArm: { a: 4, b: 152 }, fArm: { a: 0, b: 148 } }),
  ],
  {
    cycleSec: 2.8,
    props: [{ kind: 'bottle', attach: 'bothHands' }],
    stillLabels: ['Start: arms long, elbows at sides', 'End: bottles curled to shoulders'],
    arrows: [arrow(132, 106, 128, 78, 'curl')],
    description:
      'Bottle biceps curl: standing tall, elbows pinned at the sides, the forearms curl the bottles up toward the shoulders, then lower all the way down.',
  },
);

/** Seated front view: hips on a chair seat, feet flat. Thighs point toward the viewer. */
function seatedFront(o: Partial<FrontSpec>): Pose {
  const hip = P(100, 131);
  return front({
    hip,
    nArm: { a: -6, b: -4 },
    fArm: { a: 6, b: 4 },
    nLeg: { mid: P(89, 138), end: P(87, ANKLE) },
    fLeg: { mid: P(111, 138), end: P(113, ANKLE) },
    nToe: at(P(87, ANKLE), -60, 6),
    fToe: at(P(113, ANKLE), 60, 6),
    ...o,
  });
}
const CHAIR_FRONT: FigureProp = { kind: 'chair', rect: { x: 76, y: 136, w: 48, h: FLOOR - 136 } };

def(
  'bottle-shoulder-press',
  'front',
  () => [
    seatedFront({ nArm: { a: -78, b: 178 }, fArm: { a: 78, b: -178 } }),
    seatedFront({ nArm: { a: -158, b: -174 }, fArm: { a: 158, b: 174 } }),
  ],
  {
    cycleSec: 3,
    props: [CHAIR_FRONT, { kind: 'bottle', attach: 'bothHands' }],
    stillLabels: ['Start: bottles at shoulder height', 'End: arms pressed overhead'],
    arrows: [arrow(24, 40, 24, 16, 'press'), arrow(176, 40, 176, 16)],
    description:
      'Seated bottle shoulder press: sitting tall on a chair, bottles at shoulder height with elbows bent, press both arms overhead, then lower back to the shoulders.',
  },
);

def(
  'bottle-overhead-triceps',
  'side',
  () => {
    const base = {
      hip: P(76, 131),
      torso: 180,
      nLeg: { to: P(114, ANKLE), bend: 1 } as Limb,
      fLeg: { to: P(111, ANKLE), bend: 1 } as Limb,
    };
    return [
      side({ ...base, nArm: { a: 176, b: 179 }, fArm: { a: 177, b: 180 } }),
      side({ ...base, nArm: { a: 176, b: -72 }, fArm: { a: 177, b: -70 } }),
    ];
  },
  {
    cycleSec: 3,
    props: [
      { kind: 'chair', rect: { x: 56, y: 136, w: 46, h: FLOOR - 136 } },
      { kind: 'bottle', attach: 'nearHand' },
    ],
    stillLabels: ['Start: bottle overhead, arms straight', 'End: bottle lowered behind head'],
    arrows: [arrow(46, 76, 46, 50, 'extend')],
    description:
      'Seated overhead triceps extension: sitting tall, both hands hold one bottle overhead; elbows stay pointing up while the bottle lowers behind the head, then straighten the arms.',
  },
);

/* ================================================================== */
/* LEGS & HIPS                                                         */
/* ================================================================== */

def(
  'bodyweight-squat',
  'side',
  () => {
    const feet = { nLeg: { to: P(101, ANKLE), bend: 1 } as Limb, fLeg: { to: P(98, ANKLE), bend: 1 } as Limb };
    return [
      standSide(100, { ...feet, nArm: { a: 10, b: 160 }, fArm: { a: 8, b: 158 } }),
      side({ hip: P(79, 138), torso: 146, head: 156, nArm: { a: 52, b: 150 }, fArm: { a: 50, b: 148 }, ...feet }),
    ];
  },
  {
    cycleSec: 3,
    stillLabels: ['Start: standing, hands at chest', 'End: thighs near parallel, knees over toes'],
    arrows: [arrow(60, 112, 60, 138, 'sit back')],
    description:
      'Bodyweight squat: feet about shoulder-width, the hips sit down and back while the knees travel forward over the toes and the chest stays proud, then drive up to standing.',
  },
);

def(
  'backpack-squat',
  'side',
  () => {
    const feet = { nLeg: { to: P(101, ANKLE), bend: 1 } as Limb, fLeg: { to: P(98, ANKLE), bend: 1 } as Limb };
    return [
      standSide(100, { ...feet, nArm: { a: 12, b: 158 }, fArm: { a: 10, b: 156 } }),
      side({ hip: P(81, 135), torso: 150, head: 158, nArm: { a: 46, b: 166 }, fArm: { a: 44, b: 164 }, ...feet }),
    ];
  },
  {
    cycleSec: 3,
    props: [{ kind: 'backpack', attach: 'back' }],
    stillLabels: ['Start: backpack on, hands on straps', 'End: controlled squat, chest up'],
    arrows: [arrow(52, 112, 52, 138, 'lower')],
    description:
      'Backpack squat: wearing a loaded backpack on both shoulders and holding the straps, sit the hips down and back to a comfortable depth, then stand tall.',
  },
);

def(
  'reverse-lunge-supported',
  'side',
  () => {
    const wallHand = P(120.5, 86);
    const front = P(100, ANKLE);
    return [
      standSide(98, {
        nArm: { to: wallHand, bend: -1 },
        fArm: { a: -2, b: 2 },
        nLeg: { to: P(97, ANKLE), bend: 1 },
        fLeg: { to: front, bend: 1 },
      }),
      side({
        hip: P(70, 135),
        torso: 175,
        nArm: { to: wallHand, bend: -1 },
        fArm: { a: 2, b: 6 },
        nLeg: { to: P(30, 170), bend: 1 },
        fLeg: { to: front, bend: 1 },
        nToe: P(36.5, 179.8),
      }),
    ];
  },
  {
    cycleSec: 3.4,
    props: [wall(122)],
    stillLabels: ['Start: tall, fingertips on the wall', 'End: step back, back knee lowers'],
    arrows: [arrow(72, 187, 40, 187, 'step back'), arrow(40, 112, 40, 134, 'lower')],
    description:
      'Supported reverse lunge: one hand lightly on a wall, step one foot back and lower the back knee toward the floor with the front shin upright, then push through the front foot to stand.',
  },
);

def(
  'split-squat-supported',
  'side',
  () => {
    const wallHand = P(126.5, 92);
    const frontF = P(112, ANKLE);
    const backF = P(50, 170);
    const backToe = P(56.5, 179.8);
    return [
      side({
        hip: P(88, 106),
        torso: 178,
        nArm: { to: wallHand, bend: -1 },
        fArm: { a: -2, b: 2 },
        nLeg: { to: frontF, bend: 1 },
        fLeg: { to: backF, bend: 1 },
        fToe: backToe,
      }),
      side({
        hip: P(86, 136),
        torso: 177,
        nArm: { to: wallHand, bend: -1 },
        fArm: { a: 0, b: 4 },
        nLeg: { to: frontF, bend: 1 },
        fLeg: { to: backF, bend: 1 },
        fToe: backToe,
      }),
    ];
  },
  {
    cycleSec: 3.2,
    props: [wall(128)],
    stillLabels: ['Start: split stance, hand on wall', 'End: straight down, back knee near floor'],
    arrows: [arrow(36, 100, 36, 124, 'lower')],
    description:
      'Supported split squat: in a long split stance with a hand on the wall, lower straight down until the back knee hovers above the floor, then rise — the feet stay planted.',
  },
);

/** Supine figure, head to the left, shoulders resting at S. */
function bridgeHip(S: Point, lift: number): { hip: Point; torso: number } {
  const hip = at(S, 90 + lift, SEG.torso - SEG.shoulderDrop);
  return { hip, torso: angleTo(hip, S) };
}

def(
  'glute-bridge',
  'side',
  () => {
    const S = P(60, 171);
    const feet = { nLeg: { to: P(146, ANKLE), bend: 1 } as Limb, fLeg: { to: P(143, ANKLE), bend: 1 } as Limb };
    const arms = { nArm: { to: P(109, 176.5), bend: 1 } as Limb, fArm: { to: P(108, 176), bend: 1 } as Limb };
    return [0, 23].map((lift) => side({ ...bridgeHip(S, lift), head: -93, ...feet, ...arms }));
  },
  {
    cycleSec: 3,
    props: [MAT],
    stillLabels: ['Start: on back, knees bent, feet flat', 'End: hips up, line knees to shoulders'],
    arrows: [arrow(100, 150, 100, 128, 'hips up')],
    description:
      'Glute bridge: lying on the back with knees bent and feet flat, press through the heels to lift the hips until knees, hips and shoulders form a line, then lower slowly.',
  },
);

def(
  'single-leg-glute-bridge',
  'side',
  () => {
    const S = P(56, 171);
    const fF = P(140, ANKLE);
    const arms = { nArm: { to: P(105, 176.5), bend: 1 } as Limb, fArm: { to: P(104, 176), bend: 1 } as Limb };
    return [0, 21].map((lift) => {
      const hp = bridgeHip(S, lift);
      const knee = ik(hp.hip, fF, SEG.thigh, SEG.shin, 1, 'support leg')[0];
      const legAng = angleTo(hp.hip, knee);
      return side({
        ...hp,
        head: -93,
        ...arms,
        fLeg: { to: fF, bend: 1 },
        nLeg: { a: legAng, b: legAng },
        nToe: legAng + 30,
      });
    });
  },
  {
    cycleSec: 3.2,
    props: [MAT],
    stillLabels: ['Start: one leg extended, hips down', 'End: hips lifted on one foot'],
    arrows: [arrow(92, 150, 92, 128, 'hips up')],
    description:
      'Single-leg glute bridge: on the back with one foot planted and the other leg extended in line with the bent thigh, push through the planted heel to lift the hips level, then lower.',
  },
);

def(
  'backpack-rdl',
  'side',
  () => {
    const feet = { nLeg: { to: P(101, ANKLE), bend: 1 } as Limb, fLeg: { to: P(98, ANKLE), bend: 1 } as Limb };
    const hip = P(76, 107);
    const torso = 124;
    const sh = at(hip, torso, SEG.torso - SEG.shoulderDrop);
    return [
      standSide(98, { ...feet, nArm: { a: 6, b: 6 }, fArm: { a: 4, b: 4 } }),
      side({
        hip,
        torso,
        head: 128,
        nArm: { to: P(sh.x - 1, sh.y + 49.3), bend: 1 },
        fArm: { to: P(sh.x - 3, sh.y + 49.3), bend: 1 },
        ...feet,
      }),
    ];
  },
  {
    cycleSec: 3.4,
    props: [{ kind: 'backpack', attach: 'bothHands' }],
    stillLabels: ['Start: tall, pack in front of thighs', 'End: hips back, flat back, knees soft'],
    arrows: [arrow(62, 98, 42, 98, 'hips back')],
    description:
      'Backpack Romanian deadlift: holding a backpack in front of the thighs with soft knees, push the hips back so the pack slides down the legs with a flat back, then drive the hips forward to stand.',
  },
);

function calfFrames(x: number, extra: (raised: boolean) => Partial<SideSpec>): Pose[] {
  const toe = P(x + 11.6, FLOOR);
  const lifted = P(x + 3.5, FLOOR - Math.sqrt(SEG.foot ** 2 - 8.1 ** 2));
  const dx = lifted.x - x;
  const dy = lifted.y - ANKLE;
  const make = (raised: boolean) =>
    side({
      hip: P(x + (raised ? dx : 0), STAND_Y + (raised ? dy : 0)),
      torso: 180,
      nArm: { a: 3, b: 5 },
      fArm: { a: -3, b: 1 },
      nLeg: { to: raised ? lifted : P(x, ANKLE), bend: 1 },
      fLeg: { to: raised ? P(lifted.x - 2.5, lifted.y) : P(x - 2.5, ANKLE), bend: 1 },
      nToe: toe,
      fToe: P(toe.x - 2.5, FLOOR),
      ...extra(raised),
    });
  return [make(false), make(true)];
}

def(
  'calf-raise',
  'side',
  () => calfFrames(98, () => ({})),
  {
    cycleSec: 2.4,
    stillLabels: ['Start: feet flat', 'End: up on the balls of the feet'],
    arrows: [arrow(124, 176, 124, 158, 'heels up')],
    description:
      'Calf raise: standing tall with feet hip-width apart, rise up onto the balls of the feet, pause, then lower the heels slowly to the floor.',
  },
);

def(
  'single-leg-calf-raise',
  'side',
  () =>
    calfFrames(96, () => ({
      nArm: { to: P(138.5, 82), bend: -1 },
      fLeg: { a: 6, b: -72 },
      fToe: -40,
    })),
  {
    cycleSec: 2.6,
    props: [wall(140)],
    stillLabels: ['Start: on one foot, hand on wall', 'End: heel lifted high'],
    arrows: [arrow(124, 176, 124, 158, 'heel up')],
    description:
      'Single-leg calf raise: one hand on a wall for balance and the other foot lifted behind, rise onto the ball of the standing foot, then lower the heel slowly.',
  },
);

def(
  'wall-balance',
  'side',
  () => {
    const make = (thigh: number, lean: number) =>
      side({
        hip: P(96, STAND_Y),
        torso: 180 + lean,
        nArm: { to: P(138.5, 84), bend: -1 },
        fArm: { a: -4, b: 0 },
        nLeg: { a: thigh, b: 6 },
        nToe: 84,
        fLeg: { to: P(96, ANKLE), bend: 1 },
      });
    return [make(52, 0), make(60, -1.5)];
  },
  {
    cycleSec: 4,
    props: [wall(140)],
    stillLabels: ['Hold: hand on wall, one knee lifted', 'Small sway, stay tall'],
    arrows: [arrow(150, 140, 150, 122, 'hold')],
    description:
      'Wall-supported balance: standing tall with a hand on the wall, lift one foot so the knee rises in front, and hold steady while breathing calmly.',
  },
);

/* ================================================================== */
/* CORE                                                                */
/* ================================================================== */

/** Supine base used by dead bug and reverse crunch: head left. */
const SUPINE_HIP = P(112, 171);

def(
  'dead-bug',
  'side',
  () => {
    const t = (o: Partial<SideSpec>) =>
      side({
        hip: SUPINE_HIP,
        torso: -90,
        head: -92,
        nArm: { a: 180, b: 180 },
        fArm: { a: 178, b: 178 },
        nLeg: { a: 180, b: 90 },
        fLeg: { a: 178, b: 88 },
        nToe: 150,
        fToe: 148,
        ...o,
      });
    return [
      t({}),
      t({ nArm: { a: -96, b: -96 }, fLeg: { a: 94, b: 94 }, fToe: 140 }),
      t({}),
      t({ fArm: { a: -96, b: -96 }, nLeg: { a: 94, b: 94 }, nToe: 140 }),
    ];
  },
  {
    cycleSec: 5,
    loop: 'cycle',
    props: [MAT],
    stillLabels: ['Start: arms up, knees over hips', 'Opposite arm and leg reach long'],
    arrows: [arrow(160, 132, 176, 150, 'reach')],
    description:
      'Dead bug: lying on the back with arms pointing up and knees bent over the hips, slowly reach one arm overhead and the opposite leg long, keeping the lower back down, then switch sides.',
  },
);

/** Quadruped (hands and knees) base, facing right. */
const QUAD_KNEE = P(86, 176);
const QUAD_HAND = P(127, HAND_FLOOR);
function quad(o: Partial<SideSpec> & { thigh?: number } = {}): Pose {
  const hip = at(QUAD_KNEE, o.thigh ?? 180, SEG.thigh);
  const torso = o.torso ?? 104;
  return side({
    hip,
    torso,
    head: torso,
    nArm: { to: QUAD_HAND, bend: -1 },
    fArm: { to: P(QUAD_HAND.x - 2, QUAD_HAND.y), bend: -1 },
    nLeg: { mid: QUAD_KNEE, end: at(QUAD_KNEE, -89, SEG.shin) },
    fLeg: { mid: P(QUAD_KNEE.x - 2, QUAD_KNEE.y), end: at(P(QUAD_KNEE.x - 2, QUAD_KNEE.y), -89, SEG.shin) },
    nToe: -150,
    fToe: -150,
    ...o,
  });
}

def(
  'bird-dog',
  'side',
  () => [
    quad(),
    quad({ nArm: { a: 96, b: 96 }, fLeg: { a: -91, b: -91 }, fToe: 6 }),
    quad(),
    quad({ fArm: { a: 96, b: 96 }, nLeg: { a: -91, b: -91 }, nToe: 6 }),
  ],
  {
    cycleSec: 5,
    loop: 'cycle',
    props: [MAT],
    stillLabels: ['Start: hands under shoulders, knees under hips', 'Opposite arm and leg reach long'],
    arrows: [arrow(150, 108, 172, 108, 'reach'), arrow(40, 128, 18, 128)],
    description:
      'Bird dog: on hands and knees with a flat back, reach one arm forward and the opposite leg back until level with the body, hold briefly, return, then switch.',
  },
);

def(
  'forearm-plank',
  'side',
  () => {
    const E = P(128, 175.5);
    const S = P(128, 175.5 - SEG.upperArm);
    const A = P(14, 172);
    const hand = P(152, 176.5);
    const thHold = angleTo(A, S);
    const knee = P(52, 174.5);
    const hipSet = upper(circles(knee, SEG.thigh, S, SEG.torso - SEG.shoulderDrop));
    const arms = { nArm: { mid: E, end: hand } as Limb, fArm: { mid: P(E.x - 2, E.y), end: P(hand.x - 2, hand.y) } as Limb };
    const toes = { nToe: P(A.x + 6, FLOOR), fToe: P(A.x + 4.5, FLOOR) };
    return [
      side({
        hip: hipSet,
        torso: angleTo(hipSet, S),
        ...arms,
        nLeg: { to: A, bend: 1 },
        fLeg: { to: P(A.x + 1.2, A.y - 0.6), bend: 1 },
        ...toes,
      }),
      side({
        hip: at(A, thHold, 76),
        torso: thHold,
        ...arms,
        nLeg: { to: A, bend: 1 },
        fLeg: { to: P(A.x + 1.2, A.y - 0.6), bend: 1 },
        ...toes,
      }),
    ];
  },
  {
    cycleSec: 5,
    props: [MAT],
    stillLabels: ['Set up: forearms down, knees down', 'Hold: straight line head to heels'],
    arrows: [arrow(74, 148, 74, 132, 'lift & brace')],
    description:
      'Forearm plank: elbows under the shoulders and forearms on the mat, lift the knees so the body forms one straight line from head to heels, and hold while breathing steadily.',
  },
);

def(
  'incline-plank',
  'side',
  () => {
    const A = P(42, 172);
    const H = TABLE_EDGE;
    const sh = lineShoulder(A, 118);
    const th = solve((d) => dist(sh(d), H) - 48.5, 160, 90);
    const S = sh(th);
    const hipPike = upper(circles(A, 74.5, S, SEG.torso - SEG.shoulderDrop));
    const common = {
      nArm: { to: H, bend: -1 } as Limb,
      fArm: { to: P(H.x - 1, H.y), bend: -1 } as Limb,
      nLeg: { to: A, bend: 1 } as Limb,
      fLeg: { to: P(A.x + 1.2, A.y - 0.6), bend: 1 } as Limb,
      nToe: P(A.x + 6, FLOOR),
      fToe: P(A.x + 4.5, FLOOR),
    };
    const pikeTorso = angleTo(hipPike, S);
    return [
      side({ hip: hipPike, torso: pikeTorso, head: th, ...common }),
      side({ hip: at(A, th, 76), torso: th, ...common }),
    ];
  },
  {
    cycleSec: 5,
    props: [TABLE],
    stillLabels: ['Set up: hands on table, hips slightly high', 'Hold: straight line head to heels'],
    arrows: [arrow(40, 60, 40, 84, 'hips down')],
    description:
      'Incline plank: hands on a sturdy table edge, walk the feet back and lower the hips until the body is one straight line from head to heels, then hold and breathe.',
  },
);

/**
 * Side planks are drawn facing the viewer (body lying across the picture, head left),
 * so the lower ("near") shoulder sits on the forearm and the upper hand rests on the hip.
 */
function sidePlank(knees: boolean): Pose[] {
  const E = P(50, 176);
  const dummy: Limb = { a: 0, b: 0 };
  const tmpFront = (torso: number) => front({ hip: P(0, 0), torso, nArm: dummy, fArm: dummy, nLeg: dummy, fLeg: dummy });
  /** Lower shoulder -> lower hip distance (constant for the front-view skeleton). */
  const side0 = tmpFront(-100);
  const sideLen = dist(side0.nearShoulder, side0.nearHip);
  /**
   * One frame: the upper arm tilts `tilt` degrees toward the feet; the lower hip sits where it
   * keeps both the torso and the leg (or thigh) at full length from `anchor`.
   */
  const frame = (tilt: number, anchor: Point, reach: number, pick: typeof upper, legs: (h: { low: Point; top: Point }) => [Limb, Limb, Toe, Toe]) => {
    const nS = at(E, 180 - tilt, SEG.upperArm);
    const low = pick(circles(nS, sideLen, anchor, reach));
    const want = angleTo(nS, low);
    const torso = solve((d) => {
      const t = tmpFront(d);
      return angleTo(t.nearShoulder, t.nearHip) - want;
    }, -80, -175);
    const t = tmpFront(torso);
    const hip = P(nS.x - t.nearShoulder.x, nS.y - t.nearShoulder.y);
    const top = P(hip.x + t.farHip.x, hip.y + t.farHip.y);
    const [nLeg, fLeg, nToe, fToe] = legs({ low: P(hip.x + t.nearHip.x, hip.y + t.nearHip.y), top });
    return front({
      hip,
      torso,
      head: torso - 6,
      nArm: { mid: E, end: P(E.x - SEG.forearm, E.y + 0.5) },
      fArm: { to: at(top, torso, 6), bend: 1 },
      nLeg,
      fLeg,
      nToe,
      fToe,
    });
  };
  if (knees) {
    // Knees bent ~90 degrees with the feet behind: the shins recede from the viewer, so they
    // are drawn short (foreshortened) and angled up-right.
    const nS0 = at(E, 180, SEG.upperArm);
    const kneeLow = P(nS0.x + Math.sqrt((sideLen + SEG.thigh - 0.6) ** 2 - (175 - nS0.y) ** 2), 175);
    const shinV = P(9, -13);
    const legs = (h: { low: Point; top: Point }): [Limb, Limb, Toe, Toe] => {
      const dir = angleTo(h.low, kneeLow);
      const topK = at(h.top, dir, SEG.thigh);
      return [
        { mid: kneeLow, end: add(kneeLow, shinV) },
        { mid: topK, end: add(topK, shinV) },
        add(add(kneeLow, shinV), P(4, -1)),
        add(add(topK, shinV), P(4, -1)),
      ];
    };
    return [frame(15, kneeLow, SEG.thigh, lower, legs), frame(0, kneeLow, SEG.thigh, upper, legs)];
  }
  const nS0 = at(E, 180, SEG.upperArm);
  const footLow = P(nS0.x + Math.sqrt((sideLen + 75.6 - 0.5) ** 2 - (ANKLE - nS0.y) ** 2), ANKLE);
  const footTop = P(footLow.x + 1, footLow.y - 8);
  const legs = (): [Limb, Limb, Toe, Toe] => [
    { to: footLow, bend: 1 },
    { to: footTop, bend: 1 },
    P(footLow.x + 5, footLow.y - 4),
    P(footTop.x + 5, footTop.y - 4),
  ];
  return [frame(15, footLow, 75.6, lower, legs), frame(0, footLow, 75.6, upper, legs)];
}

def('side-plank-knee', 'side', () => sidePlank(true), {
  cycleSec: 5,
  props: [MAT],
  stillLabels: ['Set up: on forearm and knees, hip down', 'Hold: hips lifted, straight line'],
  arrows: [arrow(112, 132, 112, 108, 'hips up')],
  description:
    'Side plank from the knees: lying on one side with the elbow under the shoulder and knees bent, lift the hips so the body is straight from knees to head, and hold.',
});

def('side-plank', 'side', () => sidePlank(false), {
  cycleSec: 5,
  props: [MAT],
  stillLabels: ['Set up: on forearm, feet stacked', 'Hold: hips lifted, straight line'],
  arrows: [arrow(112, 132, 112, 108, 'hips up')],
  description:
    'Side plank: lying on one side with the elbow under the shoulder and feet stacked, lift the hips so the body is straight from feet to head, and hold.',
});

def(
  'reverse-crunch',
  'side',
  () => {
    const S = P(SUPINE_HIP.x - 42, 171);
    const arms = { nArm: { to: P(S.x + 46, 176.5), bend: 1 } as Limb, fArm: { to: P(S.x + 44, 176), bend: 1 } as Limb };
    const start = side({
      hip: SUPINE_HIP,
      torso: -90,
      head: -92,
      ...arms,
      nLeg: { a: 180, b: 90 },
      fLeg: { a: 178, b: 88 },
      nToe: 150,
      fToe: 148,
    });
    const curl = bridgeHip(S, 9);
    const end = side({
      ...curl,
      head: -92,
      ...arms,
      nLeg: { a: -150, b: 118 },
      fLeg: { a: -152, b: 116 },
      nToe: 178,
      fToe: 176,
    });
    return [start, end];
  },
  {
    cycleSec: 3,
    props: [MAT],
    stillLabels: ['Start: knees over hips', 'End: hips curl up, knees toward chest'],
    arrows: [arrow(104, 84, 80, 94, 'knees in')],
    description:
      'Reverse crunch: lying on the back with knees bent over the hips, gently curl the hips off the mat to bring the knees toward the chest, then lower slowly.',
  },
);

/* ================================================================== */
/* RECOVERY                                                            */
/* ================================================================== */

def(
  'easy-walk',
  'side',
  () => {
    const strideN = side({
      hip: P(98, 104),
      torso: 182,
      nArm: { a: -20, b: -8 },
      fArm: { a: 22, b: 40 },
      nLeg: { to: P(117, 175.5), bend: 1 },
      fLeg: { to: P(79, 172), bend: 1 },
      nToe: 112,
      fToe: P(88, 179.8),
    });
    const passN = side({
      hip: P(98, STAND_Y),
      torso: 181,
      nArm: { a: 2, b: 8 },
      fArm: { a: 0, b: 6 },
      nLeg: { to: P(99, ANKLE), bend: 1 },
      fLeg: { a: 14, b: -24 },
      fToe: 50,
    });
    const strideF = side({
      hip: P(98, 104),
      torso: 182,
      nArm: { a: 22, b: 40 },
      fArm: { a: -20, b: -8 },
      nLeg: { to: P(79, 172), bend: 1 },
      fLeg: { to: P(117, 175.5), bend: 1 },
      nToe: P(88, 179.8),
      fToe: 112,
    });
    const passF = side({
      hip: P(98, STAND_Y),
      torso: 181,
      nArm: { a: 0, b: 6 },
      fArm: { a: 2, b: 8 },
      nLeg: { a: 14, b: -24 },
      nToe: 50,
      fLeg: { to: P(99, ANKLE), bend: 1 },
    });
    return [strideN, passN, strideF, passF];
  },
  {
    cycleSec: 1.6,
    loop: 'cycle',
    stillLabels: ['Heel lands in front', 'Other leg steps through'],
    arrows: [arrow(130, 150, 156, 150, 'easy pace')],
    description:
      'Easy walk: relaxed, upright walking at a conversational pace — heel lands in front, the body rolls over the foot, and the arms swing naturally.',
  },
);

def(
  'cat-cow',
  'side',
  () => [
    quad({ thigh: 175, torso: 101, head: 28, bow: 9 }),
    quad({ thigh: -177, torso: 106, head: 140, bow: -7 }),
  ],
  {
    cycleSec: 5,
    props: [MAT],
    stillLabels: ['Cat: back rounds up, head drops', 'Cow: back sinks gently, chest and gaze lift'],
    arrows: [arrow(106, 112, 106, 96, 'round'), arrow(80, 154, 80, 166, 'arch')],
    description:
      'Cat-cow: on hands and knees, slowly round the whole back up toward the ceiling while the head drops, then let the belly sink and lift the chest and gaze, moving with the breath.',
  },
);

def(
  'thoracic-rotation',
  'side',
  () => {
    // Seen from above: lying on one side, hips and knees bent to 90 degrees, arms reaching forward.
    const hip = P(130, 116);
    const torso = -90;
    const sh = at(hip, torso, SEG.torso - SEG.shoulderDrop);
    const base = {
      hip,
      torso,
      fArm: { a: 179, b: 179 } as Limb,
      nLeg: { a: 180, b: 90 } as Limb,
      fLeg: { a: 179, b: 89 } as Limb,
      nToe: 90,
      fToe: 90,
    };
    return [
      side({ ...base, head: -94, nArm: { a: 181, b: 181 } }),
      side({ ...base, head: -90, nArm: { mid: P(sh.x, sh.y - 8), end: P(sh.x, sh.y - 15) } }),
      side({ ...base, head: -86, nArm: { a: 2, b: 2 } }),
    ];
  },
  {
    cycleSec: 6,
    props: [{ kind: 'mat', rect: { x: 18, y: 38, w: 166, h: 138 } }],
    stillLabels: ['Seen from above: on your side, arms together', 'Top arm opens across, chest turns up'],
    arrows: [arrow(44, 66, 44, 160, 'open')],
    description:
      'Side-lying thoracic rotation (open book), seen from above: lying on one side with hips and knees bent, arms together in front; the top arm sweeps open to the other side as the chest turns up, then returns.',
  },
);

def(
  'chest-stretch-wall',
  'side',
  () => {
    const elbow = P(49.5, 59.5);
    const make = (hipX: number, upperLen: number) => {
      const p = side({
        hip: P(hipX, STAND_Y + 0.3),
        torso: 180,
        nArm: { a: 0, b: 0 },
        fArm: { a: 6, b: 12 },
        nLeg: { to: P(74, ANKLE), bend: 1 },
        fLeg: { to: P(85, ANKLE), bend: 1 },
      });
      // Upper arm reaches back to the wall at shoulder height.
      const sh = p.nearShoulder;
      const e = at(sh, angleTo(sh, elbow), upperLen);
      return { ...p, nearElbow: round(e), nearHand: round(P(e.x, e.y - SEG.forearm)) };
    };
    return [make(73, 24), make(76, 26.5)];
  },
  {
    cycleSec: 5,
    props: [wall(40)],
    stillLabels: ['Start: forearm on wall, elbow at shoulder height', 'End: body turns gently away'],
    arrows: [arrow(128, 110, 150, 110, 'turn away gently')],
    description:
      'Wall chest stretch: forearm resting on a wall with the elbow at shoulder height, gently turn the body away from the wall until a mild stretch is felt across the chest; hold and breathe.',
  },
);

def(
  'hip-flexor-stretch',
  'side',
  () => {
    const K = P(76, 175);
    const backFoot = at(K, -89, SEG.shin);
    const frontFoot = P(117, ANKLE);
    const make = (thigh: number) => {
      const hip = at(K, thigh, SEG.thigh);
      const onHips: Limb = { to: add(at(hip, 180, 7), P(2, 0)), bend: -1 };
      return side({
        hip,
        torso: 180,
        nArm: onHips,
        fArm: onHips,
        nLeg: { mid: K, end: backFoot },
        fLeg: { to: frontFoot, bend: 1 },
        nToe: -150,
      });
    };
    return [make(180), make(166)];
  },
  {
    cycleSec: 5,
    props: [MAT],
    stillLabels: ['Start: half-kneeling, tall torso', 'End: hips shift gently forward'],
    arrows: [arrow(78, 30, 100, 30, 'shift forward')],
    description:
      'Half-kneeling hip flexor stretch: one knee down on a mat and the other foot in front, tuck the tailbone slightly and shift the hips gently forward until a mild stretch is felt at the front of the hip.',
  },
);

def(
  'hamstring-stretch-gentle',
  'side',
  () => {
    const nF = P(130, 175.5);
    const fF = P(92, ANKLE);
    const make = (hip: Point, torso: number, handT: number) => {
      const fk = ik(hip, fF, SEG.thigh, SEG.shin, 1, 'back leg')[0];
      const onThigh = lerpP(hip, fk, handT);
      return side({
        hip,
        torso,
        nArm: { to: add(onThigh, P(1.5, -3)), bend: -1 },
        fArm: { to: add(onThigh, P(-0.5, -3)), bend: -1 },
        nLeg: { to: nF, bend: 1 },
        fLeg: { to: fF, bend: 1 },
        nToe: 152,
      });
    };
    const h0 = upper(circles(nF, 75.4, fF, 70));
    const h1 = upper(circles(nF, 75.4, fF, 63));
    return [make(h0, 180, 0.22), make(h1, 143, 0.62)];
  },
  {
    cycleSec: 5,
    stillLabels: ['Start: heel forward, toes up, back knee soft', 'End: hinge gently, back stays long'],
    arrows: [arrow(70, 84, 82, 70, 'hinge gently')],
    description:
      'Gentle standing hamstring stretch: one heel forward with the toes up and that knee straight, the back knee softly bent; hinge forward from the hips with a long back until a mild stretch is felt behind the thigh.',
  },
);

def(
  'quad-stretch-supported',
  'side',
  () => {
    const make = (thigh: number, shin: number) => {
      const hip = P(96, STAND_Y);
      const knee = at(hip, thigh, SEG.thigh);
      const foot = at(knee, shin, SEG.shin);
      return side({
        hip,
        torso: 180,
        nArm: { to: foot, bend: -1 },
        fArm: { to: P(138.5, 82), bend: -1 },
        nLeg: { mid: knee, end: foot },
        fLeg: { to: P(96, ANKLE), bend: 1 },
        nToe: shin - 70,
      });
    };
    return [make(2, -152), make(-5, -171)];
  },
  {
    cycleSec: 5,
    props: [wall(140)],
    stillLabels: ['Start: hand on wall, hold the ankle', 'End: heel eases toward the glute'],
    arrows: [arrow(40, 130, 40, 108, 'heel up')],
    description:
      'Supported quad stretch: one hand on a wall, bend one knee and hold that ankle behind you, knees side by side; ease the heel toward the glute until a mild stretch is felt at the front of the thigh.',
  },
);

def(
  'childs-pose',
  'side',
  () => {
    const K = P(100, 175);
    const F = at(K, -89, SEG.shin);
    const H = P(154, 177);
    const legs = (hip: Point) => ({
      nLeg: { mid: K, end: F } as Limb,
      fLeg: { mid: P(K.x - 2, K.y), end: P(F.x - 2, F.y) } as Limb,
      nToe: -150,
      fToe: -150,
      hip,
    });
    return [
      side({ ...legs(at(K, 180, 38)), torso: 95, head: 92, nArm: { to: H, bend: 1 }, fArm: { to: P(H.x - 2, H.y), bend: 1 } }),
      side({ ...legs(at(K, -110, 38)), torso: 82, head: 74, nArm: { to: H, bend: 1 }, fArm: { to: P(H.x - 2, H.y), bend: 1 } }),
    ];
  },
  {
    cycleSec: 6,
    props: [MAT],
    stillLabels: ['Start: hands and knees, arms reaching', 'End: hips back toward heels, chest rests'],
    arrows: [arrow(84, 124, 62, 140, 'sit back')],
    description:
      "Child's pose: from hands and knees with the arms reaching forward, sink the hips back toward the heels and let the chest rest on the thighs and the forehead near the mat; breathe slowly.",
  },
);

/* ================================================================== */
/* POSTURE                                                             */
/* ================================================================== */

def(
  'chin-nods',
  'side',
  () => [standSide(96, { head: 182 }), standSide(96, { head: 166 })],
  {
    cycleSec: 3,
    stillLabels: ['Start: head level, eyes forward', 'End: small nod, chin slightly down'],
    arrows: [arrow(124, 32, 126, 46, 'tiny nod')],
    description:
      'Chin nods: standing tall with the head level, make a very small, slow nod as if saying "yes", keeping the neck long and relaxed, then return to level.',
  },
);

def(
  'wall-slides',
  'front',
  () => [
    standFront(100, { nArm: { a: -100, b: -174 }, fArm: { a: 100, b: 174 } }),
    standFront(100, { nArm: { a: -150, b: -162 }, fArm: { a: 150, b: 162 } }),
  ],
  {
    cycleSec: 4,
    props: [{ kind: 'wall', rect: { x: 34, y: 6, w: 132, h: FLOOR - 6 } }],
    stillLabels: ['Start: back on wall, arms in a W', 'End: arms slide up along the wall'],
    arrows: [arrow(26, 124, 26, 98, 'slide up'), arrow(174, 124, 174, 98)],
    description:
      'Wall slides: standing with the back, head and arms against a wall, elbows bent in a W, slide the arms up the wall as far as is comfortable while keeping contact, then slide back down.',
  },
);

def(
  'wall-posture-check',
  'side',
  () => [
    standSide(74, { nArm: { a: 1, b: 3 }, fArm: { a: -1, b: 1 }, nLeg: { to: P(76, ANKLE), bend: 1 }, fLeg: { to: P(75, ANKLE), bend: 1 } }),
    standSide(74, {
      shrug: 1.6,
      head: 179,
      nArm: { a: 1, b: 3 },
      fArm: { a: -1, b: 1 },
      nLeg: { to: P(76, ANKLE), bend: 1 },
      fLeg: { to: P(75, ANKLE), bend: 1 },
    }),
  ],
  {
    cycleSec: 5,
    props: [wall(56)],
    stillLabels: ['Heels, hips, upper back and head near the wall', 'Breathe in: stay tall and relaxed'],
    arrows: [arrow(104, 46, 104, 28, 'stand tall')],
    description:
      'Wall posture check: standing with heels, hips, upper back and the back of the head close to a wall, chin level; breathe slowly and notice a tall, relaxed position.',
  },
);

/* ================================================================== */
/* FACE & GROOMING                                                     */
/* ================================================================== */

def(
  'jaw-rest',
  'front',
  () => {
    const hands = (s: number) => ({
      nArm: { to: P(89, 138 - s), bend: -1 } as Limb,
      fArm: { to: P(111, 138 - s), bend: 1 } as Limb,
    });
    return [seatedFront({ ...hands(0) }), seatedFront({ ...hands(1), shrugN: 1, shrugF: 1 })];
  },
  {
    cycleSec: 6,
    props: [CHAIR_FRONT],
    stillLabels: ['Sit tall, face and jaw relaxed', 'Slow breath, shoulders stay soft'],
    arrows: [arrow(160, 58, 160, 48, 'calm breath')],
    description:
      'Jaw rest position: sitting tall and still with hands resting on the thighs, lips gently closed, teeth slightly apart and the tongue resting; breathe slowly through the nose.',
  },
);

def(
  'relaxed-breathing',
  'front',
  () => [
    standFront(100, { nArm: { to: P(96, 92), bend: -1 }, fArm: { to: P(104, 70), bend: 1 } }),
    standFront(100, { shrugN: 2.2, shrugF: 2.2, nArm: { to: P(96, 91), bend: -1 }, fArm: { to: P(104, 68.5), bend: 1 } }),
  ],
  {
    cycleSec: 6,
    stillLabels: ['Breathe out: hands on chest and belly', 'Breathe in: chest and shoulders rise gently'],
    arrows: [arrow(132, 76, 132, 64, 'breathe in')],
    description:
      'Relaxed breathing: standing tall with one hand on the chest and one on the belly, breathe in slowly through the nose so the body gently rises, then breathe out for a little longer.',
  },
);

def(
  'shoulder-neck-release',
  'front',
  () => [
    standFront(100, { nArm: { a: -6, b: -3 }, fArm: { a: 6, b: 3 } }),
    standFront(100, { shrugN: 7, shrugF: 7, nArm: { a: -6, b: -3 }, fArm: { a: 6, b: 3 } }),
  ],
  {
    cycleSec: 3.4,
    stillLabels: ['Shoulders relaxed down', 'Shoulders lift toward ears, then drop'],
    arrows: [arrow(70, 66, 70, 48, 'lift'), arrow(130, 48, 130, 66, 'drop')],
    description:
      'Shoulder and neck release: with the head staying level and neutral, lift both shoulders up toward the ears, pause, then let them drop and relax. The head is never pulled.',
  },
);

def(
  'articulation-warmup',
  'front',
  () => [
    standFront(100, { nArm: { a: -5, b: -2 }, fArm: { a: 5, b: 2 } }),
    standFront(100, { head: 177, shrugN: 0.8, shrugF: 0.8, nArm: { a: -5, b: -2 }, fArm: { a: 5, b: 2 } }),
  ],
  {
    cycleSec: 4,
    stillLabels: ['Stand tall, face relaxed', 'Small, easy movements of lips and jaw'],
    arrows: [arrow(130, 36, 130, 28, 'easy')],
    description:
      'Articulation warm-up: standing tall and relaxed, the face makes small, easy movements — lip trills, gentle jaw opening and tongue stretches — with calm breathing.',
  },
);

/* ------------------------------------------------------------------ */

export const POSES: Record<string, PoseAnimation> = Object.fromEntries(POSE_LIST.map((p) => [p.exerciseId, p]));
