/**
 * The cabinet of the DJ visor in pixel art, around the screen of the visor piece, as v0.7.0 drew the TV of its desk.
 *
 * The wooden cabinet with its grain, its knots, its brass corners and its hard shadow; the dark frame of the tube
 * around the glass; and on the right the sunk panel with the red light, a knob and a slit of the speaker. The glass is
 * the screen of the visor: the piece draws the waveform and the needle on its own canvas, over this one. The light is
 * lit while a track plays on the deck.
 * The piece.css sets where the screen sits in the cabinet, and the sheet reads it when it draws.
 * dress(root, mirror) lays the cabinet in the piece while the bottom of the cabinet stays inside the area of the piece,
 * and draws it again when the light turns on or off.
 */

import { OUTLINE, SHADOW, dot, paint, rgb } from "../engine.js";
import { boxShadow, hash, rel } from "./deck.js";

/** @import { Tools } from "../../main.js" */
/** @import { Brush } from "../engine.js" */
/** @import { Box } from "./deck.js" */
/** @typedef {[number, number, number, number]} Rect */
/** @typedef {(layer: number, dx: number, dy: number) => number} Layered */
/** @typedef {readonly [number, number, number, boolean]} Fibre */

const MARGIN = 2;
const SHADE = 2;
const ROUND = 3;
const GLASS = rgb(11, 8, 7);
const CHARCOAL = rgb(22, 20, 19);
const CABINET = {
  face: rgb(152, 84, 52),
  light: rgb(222, 152, 112),
  dark: rgb(96, 48, 26),
  side: rgb(116, 60, 34),
  grain: rgb(134, 72, 44),
  grainDark: rgb(116, 60, 34),
  grainPale: rgb(143, 78, 48),
  grainLight: rgb(172, 102, 66),
  bead: rgb(186, 116, 78),
};
const BRASS = { face: rgb(222, 170, 70), light: rgb(246, 212, 120), fold: rgb(166, 108, 34), shine: rgb(255, 250, 205) };
const DEEP = rgb(26, 16, 10);
const MID = rgb(54, 32, 20);
const SHADED = rgb(40, 24, 15);
const DIM = rgb(33, 20, 12);
const WARM = rgb(72, 44, 26);
const TUBE = { lit: [MID, MID, MID, DEEP], across: [MID, MID, DIM, DEEP], away: [DIM, DIM, SHADED, WARM], crest: rgb(90, 58, 36), turn: WARM };
const CORNER = [5, 3, 2, 1, 1];
const NEIGHBORS = [[0, -1], [-1, 0], [1, 0], [0, 1]];
const AROUND = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]];
const RIVET = [".aa.", "aWLd", "aLmd", ".dd."];
/** @type {Readonly<Record<string, number>>} */
const RIVET_TONES = { W: BRASS.shine, L: BRASS.light, a: BRASS.fold, m: BRASS.face, d: rgb(116, 72, 15) };
const LENS = [3, 7, 7, 9, 9, 9, 7, 7, 3];
const LAMP_LIT = { rim: rgb(176, 32, 22), base: rgb(236, 58, 40), mid: rgb(255, 130, 100), shine: rgb(255, 236, 226) };
const LAMP_OFF = { rim: rgb(74, 18, 14), base: rgb(118, 30, 24), mid: rgb(168, 58, 48), shine: rgb(204, 128, 116) };
const KNOB = { outline: rgb(18, 17, 16), lit: rgb(150, 146, 142), dark: rgb(36, 34, 33), mid: rgb(95, 92, 89), face: rgb(62, 59, 57), soft: rgb(47, 45, 43) };
const KNOB_MID = ["-3,-2", "-3,-1", "-3,0", "-2,0", "-2,-1"];

/**
 * In the box R, its corners cut by the rows of CORNER.
 * @param {number} x
 * @param {number} y
 * @param {Rect} R
 */
function within(x, y, [x0, y0, x1, y1]) {
  if (x < x0 || y < y0 || x >= x1 || y >= y1) return false;
  const i = Math.min(x - x0, x1 - 1 - x), j = Math.min(y - y0, y1 - 1 - y);
  return !(j < CORNER.length && i < CORNER[j]);
}

/**
 * In the box R with round corners, grown by `grow` cells, or shrunk when it is negative.
 * @param {number} x
 * @param {number} y
 * @param {Rect} R
 * @param {number} grow
 */
function rounded(x, y, R, grow) {
  const x0 = R[0] - grow, y0 = R[1] - grow, x1 = R[2] + grow, y1 = R[3] + grow, r = Math.max(0, ROUND + grow);
  if (x < x0 || y < y0 || x >= x1 || y >= y1) return false;
  const cx = x < x0 + r ? x0 + r : x > x1 - 1 - r ? x1 - 1 - r : x, cy = y < y0 + r ? y0 + r : y > y1 - 1 - r ? y1 - 1 - r : y;
  return Math.hypot(x - cx, y - cy) <= r + 0.4;
}

/**
 * The nearest edge of R: t, b, l or r.
 * @param {number} x
 * @param {number} y
 * @param {Rect} R
 */
function side(x, y, R) {
  const ex = Math.min(x - R[0], R[2] - 1 - x), ey = Math.min(y - R[1], R[3] - 1 - y);
  return ey <= ex ? (y < (R[1] + R[3]) / 2 ? "t" : "b") : x < (R[0] + R[2]) / 2 ? "l" : "r";
}

/** @param {string} edge */
const toLight = (edge) => edge === "t" || edge === "l";

/**
 * How much the edge of R at the cell looks to the light of the top and the left, from 1 to -1, through corners of
 * radius r.
 * @param {number} x
 * @param {number} y
 * @param {Rect} R
 * @param {number} r
 */
function lean(x, y, R, r) {
  const cx = Math.min(Math.max(x, R[0] + r), R[2] - 1 - r), cy = Math.min(Math.max(y, R[1] + r), R[3] - 1 - r);
  const nx = x - cx, ny = y - cy;
  return nx || ny ? -(nx + ny) / (Math.hypot(nx, ny) * Math.SQRT2) : 0;
}

/**
 * 1 where the edge of R looks to the light, -1 where it looks away, 0 across.
 * @param {number} x
 * @param {number} y
 * @param {Rect} R
 * @param {number} r
 */
function facing(x, y, R, r) {
  const cx = Math.min(Math.max(x, R[0] + r), R[2] - 1 - r), cy = Math.min(Math.max(y, R[1] + r), R[3] - 1 - r);
  let nx = x - cx, ny = y - cy;
  if (!nx && !ny) {
    const edge = side(x, y, R);
    nx = edge === "l" ? -1 : edge === "r" ? 1 : 0;
    ny = edge === "t" ? -1 : edge === "b" ? 1 : 0;
  }
  const d = -(nx + ny) / (Math.hypot(nx, ny) * Math.SQRT2);
  return d > 0.35 ? 1 : d < -0.35 ? -1 : 0;
}

/**
 * A round sprite n cells across, in layers from the outside in, each cell from colorOf(layer, dx, dy) with dx and dy
 * from its middle, and its contact shadow one cell under it and to its right. A profile gives the width of each row
 * in place of a circle.
 * @param {Brush} P
 * @param {number} x0
 * @param {number} y0
 * @param {number} n
 * @param {Layered} colorOf
 * @param {readonly number[]} [profile]
 */
function roundSprite(P, x0, y0, n, colorOf, profile) {
  const c = (n - 1) / 2, r2 = (c + 0.5) * (c + 0.5);
  /**
   * @param {number} i
   * @param {number} j
   */
  const inside = (i, j) =>
    i >= 0 && j >= 0 && i < n && j < n && (profile ? Math.abs(i - c) <= (profile[j] - 1) / 2 : (i - c) ** 2 + (j - c) ** 2 <= r2);
  const layer = new Int8Array(n * n).fill(-1);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) if (inside(i, j)) layer[j * n + i] = 99;
  /**
   * @param {number} a
   * @param {number} b
   */
  const at = (a, b) => (a < 0 || b < 0 || a >= n || b >= n ? -1 : layer[b * n + a]);
  for (let k = 0; k < n; k++) for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    if (layer[j * n + i] !== 99) continue;
    if ([at(i - 1, j), at(i + 1, j), at(i, j - 1), at(i, j + 1)].some((q) => q !== 99 && q < k)) layer[j * n + i] = k;
  }
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) if (!inside(i, j) && inside(i - 1, j - 1)) dot(P, x0 + i, y0 + j, CABINET.side);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const k = layer[j * n + i];
    if (k >= 0) dot(P, x0 + i, y0 + j, colorOf(k, i - c, j - c));
  }
}

/**
 * The wood: the outline with round corners, the light of 1 cell on the top and the left, the thickness of 2 dark cells
 * at the bottom and 1 on the right, the face, and the edge of the opening B: shade on the top and the left, light at
 * the bottom and the right.
 * @param {Brush} P
 * @param {number} W
 * @param {number} H
 * @param {Rect} B
 */
function wood(P, W, H, B) {
  /** @type {Rect} */
  const R = [0, 0, W, H];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (!rounded(x, y, R, 0) || within(x, y, B)) continue;
    const edge = side(x, y, R);
    let color = CABINET.face;
    if (!rounded(x, y, R, -1)) color = OUTLINE;
    else if (!rounded(x, y, R, -2)) color = toLight(edge) ? CABINET.light : CABINET.dark;
    else if (!rounded(x, y, R, -3) && !toLight(edge)) color = CABINET.side;
    if (color === CABINET.face && NEIGHBORS.some(([a, b]) => within(x + a, y + b, B))) {
      const looks = facing(x, y, B, 5);
      color = looks > 0 ? CABINET.dark : looks < 0 ? CABINET.light : lean(x, y, B, 5) < 0 ? CABINET.bead : CABINET.grain;
    }
    dot(P, x, y, color);
  }
}

/**
 * The grain: fibres of 2 to 4 strokes with breaks, on the rows and the columns given, only on cells of the face and
 * not beside an outline or a control. A stroke shows only where 3 cells or more of it are free; some have a darker
 * heart at one end, or a light thread beside them.
 * @param {Brush} P
 * @param {readonly (readonly [number, number, number])[]} rows
 * @param {readonly Fibre[]} columns
 */
function grains(P, rows, columns) {
  /**
   * @param {number} a
   * @param {number} b
   * @param {number} c
   */
  const mixed = (a, b, c) => {
    let h = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263) + Math.imul(c | 0, 1274126177);
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  };
  /**
   * @param {number} a
   * @param {number} b
   */
  const on = (a, b) => a >= 0 && b >= 0 && a < P.width && b < P.height;
  /**
   * @param {number} a
   * @param {number} b
   */
  const face = (a, b) => on(a, b) && P.cells[b * P.width + a] === CABINET.face;
  const hard = new Set([OUTLINE, CHARCOAL, CABINET.side, CABINET.dark, CABINET.bead, BRASS.face, BRASS.light]);
  /**
   * @param {number} a
   * @param {number} b
   */
  const free = (a, b) => !on(a, b) || !hard.has(P.cells[b * P.width + a]);
  const grained = new Set([CABINET.grain, CABINET.grainDark, CABINET.grainPale]);
  /**
   * @param {number} a
   * @param {number} b
   */
  const grain = (a, b) => on(a, b) && grained.has(P.cells[b * P.width + a]);
  /**
   * @param {number} a
   * @param {number} b
   */
  const beside = (a, b) => grain(a, b - 1) || grain(a, b + 1);
  /**
   * @param {number} start
   * @param {number} end
   * @param {number} fixed
   * @param {boolean} flat
   * @param {number} seed
   * @param {boolean} loose
   */
  const fibre = (start, end, fixed, flat, seed, loose) => {
    let p = start + Math.floor(mixed(seed, 0, 91) * 14), n = 0;
    while (p < end) {
      const strokes = 2 + Math.floor(mixed(seed, n, 92) * 3);
      for (let t = 0; t < strokes && p < end; t++, n++) {
        const length = 3 + Math.floor(mixed(seed, n, 93) * (flat ? 12 : 4));
        /** @type {[number, number][]} */
        const cells = [];
        for (let u = 0; u < length && p + u < end; u++) cells.push(flat ? [p + u, fixed] : [fixed, p + u]);
        const step = flat && length >= 8 && mixed(seed, n, 88) < 0.3 ? (mixed(seed, n, 87) < 0.5 ? -1 : 1) : 0;
        if (step) for (let u = Math.floor(cells.length / 2); u < cells.length; u++) cells[u] = [cells[u][0], cells[u][1] + step];
        /** @param {[number, number]} cell */
        const good = ([a, b]) =>
          face(a, b) &&
          (loose || (flat ? free(a, b - 1) && free(a, b + 1) : free(a - 1, b) && free(a + 1, b))) &&
          !(flat && beside(a, b) && beside(a - 1, b) && beside(a + 1, b));
        /** @type {[number, number][][]} */
        const runs = [];
        /** @type {[number, number][]} */
        let run = [];
        for (const cell of cells) {
          if (good(cell)) run.push(cell);
          else {
            if (run.length) runs.push(run);
            run = [];
          }
        }
        if (run.length) runs.push(run);
        runs.filter((each) => each.length >= 3).forEach((each, m) => {
          const luck = mixed(seed, n + m, 85);
          const tone = luck < 0.3 && flat ? CABINET.grainDark : luck < 0.75 ? CABINET.grain : CABINET.grainPale;
          each.forEach(([a, b], u) => dot(P, a, b, each.length >= 5 && (u === 0 || u === each.length - 1) ? CABINET.grainPale : tone));
          if (flat && tone === CABINET.grain && mixed(seed, n + m, 86) < 0.25) {
            for (const [a, b] of each.slice(0, 2)) if (face(a, b + 1)) dot(P, a, b + 1, CABINET.grainLight);
          }
          if (each.length >= 8 && mixed(seed, n + m, 96) < 0.35) {
            const [a, b] = each[Math.floor(each.length / 2)], [la, lb] = flat ? [a, b - 1] : [a - 1, b];
            for (let u = -2; u <= 2; u++) {
              const qa = flat ? la + u : la, qb = flat ? lb : lb + u;
              if (face(qa, qb)) dot(P, qa, qb, CABINET.grainLight);
            }
          }
        });
        p += length + (flat ? 1 : 3 + Math.floor(mixed(seed, n, 94) * 3));
      }
      p += 20 + Math.floor(mixed(seed, n, 98) * 26);
    }
  };
  rows.forEach(([y, x0, x1], i) => fibre(x0, x1, y, true, 300 + i * 7 + y, false));
  columns.forEach(([x, y0, y1, loose], i) => fibre(y0, y1, x, false, 700 + i * 11 + x, loose));
}

/**
 * The frame of the tube: the outline on the cut corners of B and 4 bands inside it, to the glass G. Each band takes
 * the light where it looks to the top and the left, the middle tone across and the shade away; the crest of the
 * second band is light near the top left corner, and fades at its ends. Some cells of the corners are set by hand.
 * @param {Brush} P
 * @param {Rect} B
 * @param {Rect} G
 */
function tube(P, B, G) {
  const W = B[2] - B[0], H = B[3] - B[1], band = new Int8Array(W * H).fill(-1);
  /** @type {Set<string>} */
  const crest = new Set();
  /**
   * @param {number} x
   * @param {number} y
   */
  const cell = (x, y) => P.cells[y * P.width + x];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (within(B[0] + x, B[1] + y, B)) band[y * W + x] = 99;
  /**
   * @param {number} x
   * @param {number} y
   */
  const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? -1 : band[y * W + x]);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (band[y * W + x] === 99 && [at(x - 1, y), at(x + 1, y), at(x, y - 1), at(x, y + 1)].some((q) => q < 0)) band[y * W + x] = 0;
  }
  for (let k = 1; k < 5; k++) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (band[y * W + x] !== 99) continue;
    if (AROUND.some(([a, b]) => at(x + a, y + b) !== 99 && at(x + a, y + b) < k)) band[y * W + x] = k;
  }
  for (let y = B[1]; y < B[3]; y++) for (let x = B[0]; x < B[2]; x++) {
    const k = band[(y - B[1]) * W + (x - B[0])];
    if (k < 0) continue;
    let color;
    if (within(x, y, G)) color = GLASS;
    else if (k === 0) color = OUTLINE;
    else {
      const onGlass = NEIGHBORS.some(([a, b]) => within(x + a, y + b, G));
      const f = onGlass ? 4 : Math.min(4, k), looks = facing(x, y, G, 3), edge = side(x, y, G);
      color = (looks > 0 ? TUBE.lit : looks < 0 ? TUBE.away : TUBE.across)[f - 1];
      const bx = x - B[0], by = y - B[1];
      if (looks >= 0 && f === 2 && [at(bx - 1, by), at(bx + 1, by), at(bx, by - 1), at(bx, by + 1)].some((q) => q === 1)) {
        color = toLight(edge) ? TUBE.crest : TUBE.turn;
        crest.add(`${x},${y}`);
      }
    }
    dot(P, x, y, color);
  }
  for (let y = B[1]; y < B[3]; y++) for (let x = B[0]; x < B[2]; x++) {
    if (cell(x, y) === DEEP && !NEIGHBORS.some(([a, b]) => cell(x + a, y + b) === DEEP)) P.cells[y * P.width + x] = SHADED;
  }
  for (let y = B[1]; y < B[3]; y++) for (let x = B[0]; x < B[2]; x++) {
    const here = cell(x, y), left = cell(x - 1, y), right = cell(x + 1, y), up = cell(x, y - 1), down = cell(x, y + 1);
    if (here === MID && ((left === DEEP && right === DEEP) || (up === DEEP && down === DEEP))) P.cells[y * P.width + x] = SHADED;
    else if (here === DEEP && [left, right, up, down].every((q) => q === MID || q === SHADED)) P.cells[y * P.width + x] = MID;
  }
  for (let y = B[1]; y < B[3]; y++) for (let x = B[0]; x < B[2]; x++) {
    if (cell(x, y) !== TUBE.away[3] || crest.has(`${x},${y}`)) continue;
    if (!NEIGHBORS.some(([a, b]) => cell(x + a, y + b) === GLASS)) P.cells[y * P.width + x] = SHADED;
    else if (NEIGHBORS.some(([a, b]) => cell(x + a, y + b) === DEEP)) P.cells[y * P.width + x] = MID;
  }
  for (const key of crest) {
    const [x, y] = key.split(",").map(Number), next = AROUND.map(([a, b]) => [x + a, y + b]).filter(([a, b]) => crest.has(`${a},${b}`));
    if (next.length !== 1) continue;
    P.cells[y * P.width + x] = SHADED;
    P.cells[next[0][1] * P.width + next[0][0]] = SHADED;
  }
  const TR = [B[2] - 1, B[1]], BL = [B[0], B[3] - 1], TL = [B[0], B[1]];
  /** @type {[number[], number[][], number][]} */
  const fixes = [
    [TR, [[-6, 4], [-5, 4]], MID],
    [TR, [[-5, 5], [-4, 5], [-4, 6], [-3, 6], [-2, 5], [-4, 8], [-4, 9]], SHADED],
    [BL, [[4, -5], [5, -5]], MID],
    [BL, [[5, -4], [6, -4], [6, -3]], SHADED],
    [BL, [[7, -5]], DEEP],
    [TL, [[6, 7]], DEEP],
    [TR, [[-6, 7]], DEEP],
    [TL, [[8, 4], [9, 4], [6, 5], [7, 5], [5, 6], [4, 7], [4, 8], [4, 9]], MID],
    [TR, [[-9, 4], [-8, 4], [-3, 4]], MID],
    [TR, [[-7, 5], [-6, 5], [-5, 6]], SHADED],
    [TR, [[-5, 7]], TUBE.away[3]],
    [BL, [[4, -7]], DEEP],
    [BL, [[4, -6]], MID],
  ];
  for (const [[ox, oy], cells, color] of fixes) for (const [a, b] of cells) P.cells[(oy + b) * P.width + ox + a] = color;
}

/**
 * A brass corner on the corner sx, sy of the cabinet of W by H, which sits at M, M on the brush: a pentagon with legs
 * of 11 that reaches past the cabinet, its outline, the light on the edges that look up and left, the fold on the
 * others, its contact shadow on the wood and past the cabinet, and its domed rivet.
 * @param {Brush} Q
 * @param {number} W
 * @param {number} H
 * @param {number} sx
 * @param {number} sy
 */
function brass(Q, W, H, sx, sy) {
  /** @param {number} i */
  const X = (i) => (sx < 0 ? MARGIN - 1 + i : MARGIN + W - i);
  /** @param {number} j */
  const Y = (j) => (sy < 0 ? MARGIN - 1 + j : MARGIN + H - j);
  /** @type {Set<string>} */
  const plate = new Set();
  for (let j = 0; j <= 10; j++) for (let i = 0; i <= 10; i++) if (i + j >= 2 && i + j <= 13) plate.add(`${X(i)},${Y(j)}`);
  /**
   * @param {number} x
   * @param {number} y
   */
  const has = (x, y) => plate.has(`${x},${y}`);
  /**
   * @param {number} x
   * @param {number} y
   */
  const cell = (x, y) => Q.cells[y * Q.width + x];
  const woody = new Set([CABINET.face, CABINET.grain, CABINET.grainDark, CABINET.grainLight, CABINET.grainPale]);
  for (const key of plate) {
    const [x, y] = key.split(",").map(Number), a = x + 1, b = y + 1;
    if (has(a, b)) continue;
    const under = cell(a, b), next = NEIGHBORS.map(([p, r]) => cell(a + p, b + r));
    if (woody.has(under) || under === CABINET.light) {
      if ((has(a - 1, b) || has(a, b - 1)) && !next.includes(CABINET.dark)) dot(Q, a, b, CABINET.side);
    } else if (!(under >>> 24) || under === SHADOW) dot(Q, a, b, SHADOW);
    const a2 = x + 2, b2 = y + 2;
    if (!has(a2, b2) && !(cell(a2, b2) >>> 24)) dot(Q, a2, b2, SHADOW);
  }
  for (const key of plate) {
    const [x, y] = key.split(",").map(Number);
    let color = BRASS.face;
    if (!has(x - 1, y) || !has(x + 1, y) || !has(x, y - 1) || !has(x, y + 1)) color = OUTLINE;
    else {
      const lit = !has(x, y - 2) || !has(x - 2, y) || !has(x - 1, y - 1), shaded = !has(x, y + 2) || !has(x + 2, y) || !has(x + 1, y + 1);
      if (lit && !shaded) color = BRASS.light;
      else if (shaded && !lit) color = BRASS.fold;
    }
    Q.cells[y * Q.width + x] = color;
  }
  const x0 = Math.min(X(3), X(6)), y0 = Math.min(Y(3), Y(6));
  RIVET.forEach((row, b) => [...row].forEach((tone, a) => {
    if (tone !== ".") Q.cells[(y0 + b) * Q.width + x0 + a] = RIVET_TONES[tone];
  }));
}

/**
 * The red light: the ring of metal, its charcoal outline and the round lens, with a shine of 2 cells high on the left
 * and its shade low on the right; lit, with a glow around it.
 * @param {Brush} P
 * @param {number} x0
 * @param {number} y0
 * @param {boolean} lit
 */
function lamp(P, x0, y0, lit) {
  if (lit) for (let j = -2; j < 11; j++) for (let i = -2; i < 11; i++) {
    const r = Math.hypot(i - 4, j - 4);
    if (r > 4.6 && r <= 6.2) dot(P, x0 + i, y0 + j, rgb(255, 70, 50, r <= 5.4 ? 100 : 50));
  }
  const tones = lit ? LAMP_LIT : LAMP_OFF;
  roundSprite(P, x0, y0, 9, (k, dx, dy) => {
    if (k === 0) return CHARCOAL;
    if (k === 1) {
      if (dx === -1 && dy === -3) return rgb(212, 206, 196);
      return dx + dy < -2 ? rgb(176, 170, 162) : dx + dy > 2 ? rgb(96, 90, 84) : rgb(138, 132, 126);
    }
    if (dx === -1 && dy === -1) return tones.shine;
    if ((dx === -2 && dy === -1) || (dx === -1 && dy === -2)) return tones.mid;
    if (k === 2) return dx + dy >= 0 ? tones.rim : tones.base;
    if (dx + dy >= 2) return tones.rim;
    return tones.base;
  }, LENS);
}

/**
 * The black knob, with its marks of brass above it: the ring of metal lit on the top and the left, the shine of its
 * dome, the crescent of shade growing to the bottom right, and the light pointer from the middle to the mark of one
 * o'clock.
 * @param {Brush} P
 * @param {number} x0
 * @param {number} y0
 */
function knob(P, x0, y0) {
  for (const [dx, dy] of [[0, -8], [0, -7], [-5, -5], [5, -5]]) dot(P, x0 + 5 + dx, y0 + 5 + dy, BRASS.face);
  roundSprite(P, x0, y0, 11, (k, dx, dy) => {
    const s = dx + dy;
    if (k === 0) return KNOB.outline;
    if (k === 1) return s < -1 ? KNOB.lit : s > 1 ? KNOB.dark : KNOB.mid;
    const where = `${dx},${dy}`;
    if (where === "-2,-2") return KNOB.lit;
    if (KNOB_MID.includes(where)) return KNOB.mid;
    const deep = s >= 2 ? Math.floor((s - 2) / 2) : -1;
    if (k - 2 <= deep) return KNOB.dark;
    if (s >= 1 && k - 2 <= deep + 1) return KNOB.soft;
    return KNOB.face;
  });
  [[0, 0], [1, -1], [2, -2]].forEach(([a, b], r) => dot(P, x0 + 5 + a, y0 + 5 + b, r === 2 ? rgb(212, 206, 196) : rgb(248, 244, 236)));
}

/**
 * A slit of the speaker: a capsule nearly black, with the outline at its ends, and the light lip under it.
 * @param {Brush} P
 * @param {number} x0
 * @param {number} y
 */
function slit(P, x0, y) {
  for (let x = x0 + 1; x < x0 + 10; x++) dot(P, x, y, OUTLINE);
  for (let x = x0; x < x0 + 11; x++) dot(P, x, y + 1, x === x0 || x === x0 + 10 ? OUTLINE : rgb(40, 17, 7));
  for (let x = x0 + 1; x < x0 + 10; x++) dot(P, x, y + 2, x === x0 + 1 || x === x0 + 9 ? OUTLINE : rgb(56, 25, 11));
  for (let x = x0 + 1; x < x0 + 10; x++) dot(P, x, y + 3, CABINET.bead);
}

/**
 * The sunk panel: the dark bead on the top and the left, the light one at the bottom and the right, with cut corners.
 * @param {Brush} P
 * @param {number} x0
 * @param {number} y0
 * @param {number} x1
 * @param {number} y1
 */
function panel(P, x0, y0, x1, y1) {
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const dTL = x - x0 + (y - y0), dTR = x1 - 1 - x + (y - y0), dBL = x - x0 + (y1 - 1 - y), dBR = x1 - 1 - x + (y1 - 1 - y);
    if (dTL < 3 || dTR < 3 || dBL < 3 || dBR < 3) continue;
    if (dBR === 3 || (dTR === 3 && x === x1 - 1) || (dBL === 3 && y === y1 - 1)) dot(P, x, y, CABINET.bead);
    else if (dTL === 3 || dTR === 3 || dBL === 3) dot(P, x, y, CABINET.dark);
    else if (y === y0 || x === x0) dot(P, x, y, CABINET.dark);
    else if (y === y1 - 1 || x === x1 - 1) dot(P, x, y, CABINET.bead);
  }
}

/**
 * @param {Brush} brush
 * @param {Box} screen
 * @param {boolean} lit
 */
function cabinet(brush, screen, lit) {
  const W = brush.width - 2 * MARGIN - SHADE, H = brush.height - 2 * MARGIN - SHADE;
  const T = { x0: screen.x0 - MARGIN, y0: screen.y0 - MARGIN, x1: screen.x1 - MARGIN, y1: screen.y1 - MARGIN };
  /** @type {Rect} */
  const G = [T.x0 - 1, T.y0 - 2, T.x1 + 1, T.y1 + 1];
  /** @type {Rect} */
  const B = [G[0] - 5, G[1] - 5, G[2] + 5, G[3] + 5];
  /** @type {Rect} */
  const sunk = [B[2] + 3, B[1] + 2, W - 4, B[3] - 1];
  const cx = Math.floor((sunk[0] + sunk[2]) / 2), room = sunk[3] - sunk[1] - 2, content = 10 + 3 + 12 + 4;
  const gap = Math.max(1, Math.floor((room - content) / 4)), spare = room - content - 4 * gap;
  const yLamp = sunk[1] + 1 + gap + Math.floor(spare / 2), yKnob = yLamp + 10 + gap + 3, ySlit = yKnob + 12 + gap;
  const P = { cells: new Uint32Array((W + SHADE) * (H + SHADE)), width: W + SHADE, height: H + SHADE };
  boxShadow(P, 0, 0, W, H, 2, 2, 2);
  wood(P, W, H, B);
  panel(P, ...sunk);
  tube(P, B, G);
  lamp(P, cx - 4, yLamp, lit);
  knob(P, cx - 5, yKnob);
  slit(P, cx - 5, ySlit);
  const knots = [[Math.round(W * 0.63), H - 5, 1, 0], [Math.round(W * 0.3), 3, 1, 0], [2, Math.round(H * 0.55), 0, 1], [W - 5, Math.round(H * 0.4), 0, 1]];
  for (const [a, b, dx, dy] of knots) {
    if (P.cells[b * P.width + a] === CABINET.face && P.cells[(b + dy) * P.width + a + dx] === CABINET.face) {
      dot(P, a, b, CABINET.grainDark);
      dot(P, a + dx, b + dy, CABINET.grainDark);
    }
  }
  grains(
    P,
    [[2, 30, W - 8], [3, 8, W - 8], [4, 14, W - 8], [H - 6, 8, W - 8], [H - 5, 20, W - 8], [H - 4, 8, W - 8]],
    [[2, 9, H - 9, false], [3, 16, H - 16, true], [W - 3, 12, H - 12, true], [B[2] + 1, B[1] + 4, B[3] - 4, true]],
  );
  const plain = new Set([CABINET.face, CABINET.dark, CABINET.bead, CABINET.grain, CABINET.grainPale]);
  for (const [x, seed] of [[sunk[0] + 1, 41], [sunk[2] - 2, 43]]) {
    let y = sunk[1] + 3 + Math.floor(hash(seed, 0, 81) * 6), n = 0;
    while (y < sunk[3] - 3) {
      const length = 3 + Math.floor(hash(seed, n, 82) * 3), stroke = [];
      for (let u = 0; u < length && y + u < sunk[3] - 3; u++) {
        const at = y + u;
        if (P.cells[at * P.width + x] === CABINET.face && AROUND.every(([a, b]) => plain.has(P.cells[(at + b) * P.width + x + a]))) {
          stroke.push(at);
        }
      }
      for (const at of stroke) dot(P, x, at, CABINET.grain);
      y += length + 2 + Math.floor(hash(seed, n, 83) * 4);
      n++;
    }
  }
  for (let y = 0; y < P.height; y++) brush.cells.set(P.cells.subarray(y * P.width, (y + 1) * P.width), (y + MARGIN) * brush.width + MARGIN);
  for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) brass(brush, W, H, sx, sy);
}

/**
 * @param {HTMLElement} root
 * @param {Tools["mirror"]} mirror
 */
export function dress(root, mirror) {
  const host = Object.assign(document.createElement("div"), { className: "cabinet", hidden: true });
  const area = /** @type {HTMLElement} */ (root.parentElement);
  const playing = () => Boolean(mirror.state.playback?.track) && mirror.state.playback?.status === "playing";
  let lit = playing();
  const draw = () => paint(host, (brush) => cabinet(brush, rel(root, host.getBoundingClientRect()), lit));
  const fit = () => {
    host.hidden = false;
    host.hidden = host.getBoundingClientRect().bottom > area.getBoundingClientRect().bottom + 1;
  };
  const watcher = new ResizeObserver(() => requestAnimationFrame(fit));
  for (const each of [area, ...area.children]) if (each !== root) watcher.observe(each);
  root.append(host);
  draw();
  mirror.subscribe(() => {
    if (playing() === lit) return;
    lit = !lit;
    draw();
  });
}
