import { describe, expect, it } from 'vitest';
import { POSE_BUILD_WARNINGS, POSES } from '../src/content/exercises/poses';
import type { Point, Pose } from '../src/content/types';

/** Every exercise ID that must have an animation, with the view its figure uses. */
const EXPECTED: Record<string, 'side' | 'front'> = {
  // warm-up
  'march-in-place': 'side',
  'arm-circles': 'front',
  'shoulder-rolls': 'front',
  'hip-hinge-drill': 'side',
  'warmup-squat': 'side',
  // push
  'wall-pushup': 'side',
  'incline-pushup': 'side',
  'knee-pushup': 'side',
  pushup: 'side',
  'close-grip-incline-pushup': 'side',
  'pike-pushup': 'side',
  // pull
  'backpack-row-supported': 'side',
  'backpack-row-bent': 'side',
  'bottle-reverse-fly': 'side',
  'prone-ytw': 'side',
  // shoulders & arms
  'bottle-lateral-raise': 'front',
  'bottle-curl': 'side',
  'bottle-shoulder-press': 'front',
  'bottle-overhead-triceps': 'side',
  // legs & hips
  'bodyweight-squat': 'side',
  'backpack-squat': 'side',
  'reverse-lunge-supported': 'side',
  'split-squat-supported': 'side',
  'glute-bridge': 'side',
  'single-leg-glute-bridge': 'side',
  'backpack-rdl': 'side',
  'calf-raise': 'side',
  'single-leg-calf-raise': 'side',
  'wall-balance': 'side',
  // core
  'dead-bug': 'side',
  'bird-dog': 'side',
  'forearm-plank': 'side',
  'incline-plank': 'side',
  'side-plank-knee': 'side',
  'side-plank': 'side',
  'reverse-crunch': 'side',
  // recovery
  'easy-walk': 'side',
  'cat-cow': 'side',
  'thoracic-rotation': 'side',
  'chest-stretch-wall': 'side',
  'hip-flexor-stretch': 'side',
  'hamstring-stretch-gentle': 'side',
  'quad-stretch-supported': 'side',
  'childs-pose': 'side',
  // posture
  'chin-nods': 'side',
  'wall-slides': 'front',
  'wall-posture-check': 'side',
  // face & grooming
  'jaw-rest': 'front',
  'relaxed-breathing': 'front',
  'shoulder-neck-release': 'front',
  'articulation-warmup': 'front',
};

type BoneName =
  | 'torso'
  | 'nearUpperArm'
  | 'nearForearm'
  | 'farUpperArm'
  | 'farForearm'
  | 'nearThigh'
  | 'nearShin'
  | 'farThigh'
  | 'farShin';

const BONES: Record<BoneName, [keyof Pose, keyof Pose]> = {
  torso: ['neck', 'hip'],
  nearUpperArm: ['nearShoulder', 'nearElbow'],
  nearForearm: ['nearElbow', 'nearHand'],
  farUpperArm: ['farShoulder', 'farElbow'],
  farForearm: ['farElbow', 'farHand'],
  nearThigh: ['nearHip', 'nearKnee'],
  nearShin: ['nearKnee', 'nearFoot'],
  farThigh: ['farHip', 'farKnee'],
  farShin: ['farKnee', 'farFoot'],
};

/**
 * Segments that are deliberately drawn foreshortened because they point toward or away
 * from the viewer in that picture. They are excluded from the length checks only.
 */
const FORESHORTENED: Record<string, BoneName[]> = {
  // Arms swing out to the sides (toward/away from the viewer) in a side view.
  'bottle-reverse-fly': ['nearUpperArm', 'nearForearm', 'farUpperArm', 'farForearm'],
  // Seen from above: the top arm passes through "pointing at the viewer" mid-movement.
  'thoracic-rotation': ['nearUpperArm', 'nearForearm'],
  // Seated, facing the viewer: thighs point toward the camera.
  'bottle-shoulder-press': ['nearThigh', 'farThigh'],
  'jaw-rest': ['nearThigh', 'farThigh'],
  // Knees bent behind the body: shins recede from the viewer.
  'side-plank-knee': ['nearShin', 'farShin'],
};

const boneLen = (p: Pose, b: BoneName) => {
  const [a, c] = BONES[b];
  const pa = p[a] as Point;
  const pc = p[c] as Point;
  return Math.hypot(pc.x - pa.x, pc.y - pa.y);
};

const ids = Object.keys(EXPECTED);

describe('exercise pose animations', () => {
  it('has a pose for every one of the 51 exercise IDs', () => {
    expect(ids).toHaveLength(51);
    const missing = ids.filter((id) => !POSES[id]);
    expect(missing).toEqual([]);
  });

  it('built every pose without unreachable IK targets', () => {
    expect(POSE_BUILD_WARNINGS).toEqual([]);
  });

  it.each(ids)('%s: metadata is complete and the view matches', (id) => {
    const a = POSES[id];
    expect(a.exerciseId).toBe(id);
    expect(a.view).toBe(EXPECTED[id]);
    expect(a.keyframes.length).toBeGreaterThanOrEqual(2);
    expect(a.cycleSec).toBeGreaterThan(0);
    expect(['yoyo', 'cycle']).toContain(a.loop);
    expect(a.stillLabels).toHaveLength(2);
    a.stillLabels.forEach((l) => expect(l.trim().length).toBeGreaterThan(0));
    expect(a.description.trim().length).toBeGreaterThan(20);
  });

  it.each(ids)('%s: every point lies inside the viewBox and not below the floor', (id) => {
    const a = POSES[id];
    a.keyframes.forEach((k, i) => {
      for (const [name, p] of Object.entries(k) as [string, Point | undefined][]) {
        if (!p) continue;
        const where = `${id} keyframe ${i} ${name} (${p.x.toFixed(1)}, ${p.y.toFixed(1)})`;
        expect(Number.isFinite(p.x) && Number.isFinite(p.y), where).toBe(true);
        expect(p.x >= 0 && p.x <= 200 && p.y >= 0 && p.y <= 200, where).toBe(true);
        expect(p.y <= 181, `${where} is below the floor`).toBe(true);
      }
    });
    for (const arrow of a.arrows ?? []) {
      for (const p of [arrow.from, arrow.to]) expect(p.x >= 0 && p.x <= 200 && p.y >= 0 && p.y <= 200).toBe(true);
    }
  });

  it.each(ids)('%s: bone lengths stay constant (±12%) across keyframes', (id) => {
    const a = POSES[id];
    const skip = new Set(FORESHORTENED[id] ?? []);
    for (const b of Object.keys(BONES) as BoneName[]) {
      if (skip.has(b)) continue;
      const base = boneLen(a.keyframes[0], b);
      a.keyframes.forEach((k, i) => {
        const ratio = boneLen(k, b) / base;
        expect(Math.abs(ratio - 1), `${id} ${b} keyframe ${i}: ratio ${ratio.toFixed(3)}`).toBeLessThanOrEqual(0.12);
      });
    }
  });

  it.each(ids)('%s: proportions are anatomical', (id) => {
    const a = POSES[id];
    const skip = new Set(FORESHORTENED[id] ?? []);
    const k = a.keyframes[0];
    const near = (x: number, y: number) => x / y >= 0.85 && x / y <= 1.18;
    for (const side of ['near', 'far'] as const) {
      const upper = `${side}UpperArm` as BoneName;
      const fore = `${side}Forearm` as BoneName;
      const thigh = `${side}Thigh` as BoneName;
      const shin = `${side}Shin` as BoneName;
      if (!skip.has(upper) && !skip.has(fore)) {
        expect(near(boneLen(k, upper), boneLen(k, fore)), `${id} ${side} upper arm vs forearm`).toBe(true);
      }
      if (!skip.has(thigh) && !skip.has(shin)) {
        expect(near(boneLen(k, thigh), boneLen(k, shin)), `${id} ${side} thigh vs shin`).toBe(true);
      }
      if (!skip.has(thigh)) {
        expect(boneLen(k, 'torso'), `${id} torso longer than ${side} thigh`).toBeGreaterThan(boneLen(k, thigh) * 1.05);
      }
    }
  });

  it('gives each exercise its own movement (no two animations share keyframes)', () => {
    const sig = (id: string) =>
      POSES[id].keyframes.map((k) => Object.values(k).map((p) => `${Math.round(p!.x)},${Math.round(p!.y)}`).join(';')).join('|');
    const seen = new Map<string, string>();
    for (const id of ids) {
      const s = sig(id);
      expect(seen.get(s), `${id} duplicates ${seen.get(s)}`).toBeUndefined();
      seen.set(s, id);
    }
  });
});
