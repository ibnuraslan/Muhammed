import { W, H, layer, drawChar, standP, walkP, shadow } from './k.js';
import { lobbyBack, lobbyFloor } from './sets.js';
const OWNER = { body: '#a3202c', style: 'suit', tie: '#e8c24a', hat: 'top', hatC: '#1d1b22', mustache: true };
const JAN = { body: '#3f6fa8', style: 'overalls', hat: 'cap', hatC: '#2f4366', mustache: true, mustacheC: '#5a3a22', lid: .45 };
const MAN = { body: '#3f7a52', style: 'suit', tie: '#c43a2a', hair: 'swoop', hairC: '#4a2c18', glasses: true };
export async function init() { return { duration: 3, frame(x, t) {
  const cam = { x: 960, y: 560, z: 1 };
  layer(x, cam, .95, x => lobbyBack(x, t, { openL: .0 }));
  layer(x, cam, 1, x => { lobbyFloor(x, t);
    drawChar(x, 760, 1000, .95, OWNER, standP(t, { face: { mouth: 'frown', browAng: .8 }, hands: [[-60, 60], [60, 60]] }));
    drawChar(x, 1160, 990, .9, JAN, standP(t, { dir: -.4, face: { mouth: 'smirk' } }));
    drawChar(x, 1450, 1010, .95, MAN, walkP(t * 200, t, { dir: -1, face: { mouth: 'flat', sweat: 1 } })); });
  return {};
} }; }
