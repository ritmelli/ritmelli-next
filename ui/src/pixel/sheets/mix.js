/**
 * The mixing desk of v0.7.0 under the real elements of the mix piece: the brushed metal panel with its four screws,
 * its shadow on the wall and the groove between the faders and the automatic volume, and each fader upright, with the
 * marks on both sides, the dark rail with the amber rising from its foot, the cream knob, the ring of the keyboard
 * focus and the value under it.
 * It reads where the piece put each element when it draws: the rail runs the length of the range, which the piece.css
 * stands upright, and the value is the text of its output. The labels, the buttons and the text stay in the HTML;
 * the labels and the text sit over smooth metal.
 * The canvas holds no cell past the piece, so the panel leaves its last cells, right and below, to its shadow.
 *
 * The three meters of v0.7.0, once dressMeters() laid its layer in the window of the meters and while their faces
 * fit in it: the panel holds the face of each, in a box of its own, with the arc, the marks of -40, -20 and -10, the
 * red zone and the lamp of the peak, and its name under it; the layer holds the needles and their pivots. The voice
 * meter dims while the voice is muted, and its name turns red. The layer paints again, alone, each time the piece
 * turns a needle.
 */

import { CELL, OUTLINE, SHADOW, SHADOW_SOFT, dot, paint, rgb } from "../engine.js";
import { advance, write } from "../letters.js";
import { boxShadow, rel } from "./deck.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @import { Face } from "../letters.js" */
/** @typedef {{x0: number, y0: number, x1: number, y1: number}} Box */
/** @typedef {{column: number, top: number, foot: number, rise: number, value: string, focused: boolean}} Fader */

const SHADE = 2;
const METAL = {
  a: rgb(207, 203, 195),
  b: rgb(211, 207, 199),
  c: rgb(215, 211, 203),
  light2: rgb(224, 221, 214),
  light: rgb(246, 244, 239),
  shade: rgb(160, 154, 146),
  shade2: rgb(186, 181, 172),
  groove: rgb(110, 104, 96),
};
const SCREW = [".###.", "#hhx#", "#hxm#", "#xmd#", ".###."];
/** @type {Readonly<Record<string, number>>} */
const SCREW_COLORS = {
  "#": rgb(52, 40, 34),
  h: rgb(250, 248, 242),
  m: rgb(204, 200, 192),
  d: rgb(120, 112, 104),
  x: rgb(96, 90, 84),
};
const NOTCH = { dark: rgb(80, 74, 68), light: rgb(226, 223, 216) };
const RAIL = [rgb(40, 28, 22), rgb(48, 34, 26), rgb(58, 42, 34)];
const AMBER = [rgb(255, 214, 110), rgb(252, 186, 72), rgb(224, 148, 46)];
const KNOB = {
  face: rgb(240, 233, 220),
  light: rgb(252, 249, 242),
  shade: rgb(188, 178, 162),
  groove: rgb(184, 172, 154),
  front: [rgb(248, 238, 220), rgb(214, 198, 172), rgb(184, 166, 140)],
  edge: [rgb(188, 178, 162), rgb(172, 162, 144), rgb(156, 146, 127)],
};
const FOCUS = rgb(143, 74, 12);
const VALUE = rgb(78, 68, 60);

/**
 * The value under each fader: the digits and the per cent sign, 5 cells high.
 * @type {Face}
 */
const TINY = {
  "0": ["###", "#.#", "#.#", "#.#", "###"],
  "1": [".#.", "##.", ".#.", ".#.", "###"],
  "2": ["##.", "..#", ".#.", "#..", "###"],
  "3": ["##.", "..#", ".#.", "..#", "##."],
  "4": ["#.#", "#.#", "###", "..#", "..#"],
  "5": ["###", "#..", "##.", "..#", "##."],
  "6": [".##", "#..", "###", "#.#", "###"],
  "7": ["###", "..#", ".#.", ".#.", ".#."],
  "8": ["###", "#.#", "###", "#.#", "###"],
  "9": ["###", "#.#", "###", "..#", "##."],
  "%": ["#.#", "..#", ".#.", "#..", "#.#"],
};

const GAP = 4;
const FACE_ROWS = 20;
const NAME_ROWS = 6;
const ROOM = 2 + FACE_ROWS + NAME_ROWS + 2;
const ARC_TOP = 11;
const ARC_FROM_ROW = 31.1;
const ARC_RADIUS = 19.6;
const PIVOT_ROW = 18.5;
const DIM = 0.55;
const VU = {
  face: rgb(252, 186, 72),
  faceTop: rgb(224, 148, 46),
  faceLight: rgb(255, 200, 98),
  faceBottom: rgb(255, 212, 124),
  arc: rgb(110, 62, 28),
  zone: rgb(222, 44, 28),
  zoneEdge: rgb(176, 28, 18),
  peak: rgb(255, 150, 120),
  figures: rgb(60, 32, 20),
  band: rgb(60, 32, 20),
  bandLight: rgb(124, 82, 56),
  bandShade: rgb(38, 18, 10),
  name: rgb(246, 230, 200),
  nameMuted: rgb(242, 115, 94),
};

/**
 * The cells of the arc, from the middle out, for each reach of it: how many columns each row of the arc takes.
 * @type {Readonly<Record<number, readonly number[]>>}
 */
const ARCS = {
  9: [1, 1, 1, 1, 1, 1, 1],
  10: [2, 1, 1, 1, 1, 1, 1],
  11: [2, 2, 1, 1, 1, 1, 1],
  12: [2, 2, 2, 1, 1, 1, 1],
  13: [2, 2, 2, 2, 1, 1, 1],
  14: [3, 2, 2, 2, 1, 1, 1],
  15: [3, 3, 2, 2, 1, 1, 1],
};

/**
 * Where the needle points for each level in dBFS, in degrees from upright: the scale of the face runs from -40 to 0.
 * @type {readonly (readonly [number, number])[]}
 */
const SCALE = [
  [-45, -34.1],
  [-40, -34.1],
  [-30, -13.3],
  [-20, 0],
  [-15, 13.3],
  [-10, 34.1],
  [-7, 36.5],
  [-5, 39.6],
  [-3, 43],
  [0, 50],
];

/**
 * The name under each face, 6 cells high with strokes of 2: the letters of voice, music and game, in English and in
 * Portuguese.
 * @type {Face}
 */
const NAME = {
  V: ["##.##", "##.##", "##.##", "##.##", ".###.", "..#.."],
  O: [".###.", "##.##", "##.##", "##.##", "##.##", ".###."],
  Z: ["#####", "...##", "..##.", ".##..", "##...", "#####"],
  D: ["####.", "##.##", "##.##", "##.##", "##.##", "####."],
  I: ["##", "##", "##", "##", "##", "##"],
  S: [".####", "##...", ".###.", "...##", "...##", "####."],
  C: [".####", "##...", "##...", "##...", "##...", ".####"],
  J: ["...##", "...##", "...##", "...##", "##.##", ".###."],
  G: [".####", "##...", "##.##", "##.##", "##.##", ".####"],
  E: ["#####", "##...", "####.", "##...", "##...", "#####"],
  R: ["####.", "##.##", "##.##", "####.", "##.##", "##.##"],
  A: [".###.", "##.##", "##.##", "#####", "##.##", "##.##"],
  M: ["##...##", "###.###", "#######", "##.#.##", "##...##", "##...##"],
  U: ["##.##", "##.##", "##.##", "##.##", "##.##", ".###."],
};

/**
 * @param {number} a
 * @param {number} b
 * @param {number} [c]
 */
function grain(a, b, c = 0) {
  const h = Math.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453;
  return h - Math.floor(h);
}

/**
 * A box with an outline, its corners cut in steps of `step` cells, the light on its top and left and the shade on its
 * bottom and right.
 * @param {Brush} brush
 * @param {Box} box
 * @param {number} face
 * @param {number} light
 * @param {number} shade
 * @param {number} [step]
 */
function bevel(brush, { x0, y0, x1, y1 }, face, light, shade, step = 1) {
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const dx = Math.min(x - x0, x1 - 1 - x), dy = Math.min(y - y0, y1 - 1 - y);
      if (dx + dy < step) continue;
      if (dx + dy === step || dx === 0 || dy === 0) {
        dot(brush, x, y, OUTLINE);
        continue;
      }
      const lit = x - x0 === 1 || y - y0 === 1 || (dx + dy === step + 1 && x - x0 < 3 && y - y0 < 3);
      const shaded = x1 - 1 - x === 1 || y1 - 1 - y === 1;
      dot(brush, x, y, shaded ? shade : lit ? light : face);
    }
  }
}

/**
 * The hard shadow of a knob, which stands off the panel: one column on its right and three rows under it.
 * @param {Brush} brush
 * @param {Box} box
 */
function knobShadow(brush, { x0, y0, x1, y1 }) {
  for (let y = y0 + 2; y < y1; y++) dot(brush, x1, y, SHADOW);
  dot(brush, x1 - 1, y1 - 1, SHADOW);
  for (let d = 0; d < 3; d++) {
    const inset = d === 2 ? 1 : 0;
    for (let x = x0 + 1 + inset; x <= x1 - inset; x++) dot(brush, x, y1 + d, SHADOW);
  }
}

/**
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 */
function wallShadow(brush, width, height) {
  for (let y = SHADE; y < height + SHADE; y++) {
    for (let x = SHADE; x < width + SHADE; x++) {
      const ex = Math.min(x - SHADE, width + SHADE - 1 - x), ey = Math.min(y - SHADE, height + SHADE - 1 - y);
      const past = x >= width || y >= height || Math.min(x, width - 1 - x) + Math.min(y, height - 1 - y) < 2;
      if (ex + ey >= 2 && past) dot(brush, x, y, SHADOW);
    }
  }
}

/**
 * The brushed metal: streaks of a lighter tone in columns, other ones under the groove, and smooth metal where a
 * text sits.
 * @param {number} x
 * @param {number} y
 * @param {number} split
 * @param {Box[]} smooth
 */
function brushed(x, y, split, smooth) {
  if (smooth.some((box) => x >= box.x0 && x < box.x1 && y >= box.y0 && y < box.y1)) return METAL.b;
  const under = y > split ? 7 : 0, length = 4 + Math.floor(grain(x, 5 + under) * 11);
  const streak = Math.floor((y + grain(x, 1 + under) * 30) / length);
  if (grain(x, streak, 2 + under) >= 0.2) return METAL.b;
  return x % 2 ? METAL.a : METAL.c;
}

/**
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 * @param {number} split
 * @param {Box[]} smooth
 */
function panel(brush, width, height, split, smooth) {
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const ex = Math.min(x, width - 1 - x), ey = Math.min(y, height - 1 - y);
      if (ex + ey < 2) continue;
      let color;
      if (ex + ey === 2 || ex === 0 || ey === 0) color = OUTLINE;
      else if (y === 1 || x === 1 || (ex + ey === 3 && x < width / 2 && y < height / 2)) color = METAL.light;
      else if (y === height - 2 || x === width - 2 || ex + ey === 3) color = METAL.shade;
      else if (y === height - 3 || x === width - 3) color = METAL.shade2;
      else if (y === 2 || x === 2) color = METAL.light2;
      else color = brushed(x, y, split, smooth);
      dot(brush, x, y, color);
    }
  }
  for (let x = 2; x < width - 2; x++) {
    dot(brush, x, split + 1, METAL.groove);
    dot(brush, x, split + 2, METAL.light);
  }
}

/**
 * @param {Brush} brush
 * @param {number} x
 * @param {number} y
 */
function screw(brush, x, y) {
  SCREW.forEach((row, j) => {
    [...row].forEach((bit, i) => {
      if (bit !== ".") dot(brush, x + i, y + j, SCREW_COLORS[bit]);
    });
  });
  SCREW.forEach((row, j) => {
    [...row].forEach((bit, i) => {
      const below = SCREW[j + 1]?.[i + 1] ?? ".";
      if (bit !== "." && below === "." && !(i === row.length - 2 && j === SCREW.length - 2)) {
        dot(brush, x + i + 1, y + j + 1, SHADOW_SOFT);
      }
    });
  });
}

/**
 * The marks every 5 cells on both sides, and the rail: an outline with round ends around 3 cells, the left one in
 * the shade.
 * @param {Brush} brush
 * @param {Fader} fader
 */
function rail(brush, { column, top, foot }) {
  const end = foot - 1, travel = end - top - 11;
  const marks = Math.floor(travel / 5) + 1, first = top + 5 + Math.floor((travel - (marks - 1) * 5) / 2);
  for (let k = 0; k < marks; k++) {
    const y = first + 5 * k;
    for (const [a, b] of [[column - 16, column - 11], [column + 12, column + 17]]) {
      for (let x = a; x < b; x++) {
        dot(brush, x, y, NOTCH.dark);
        dot(brush, x, y + 1, NOTCH.light);
      }
    }
  }
  for (let y = top; y < end; y++) {
    for (let x = column - 2; x <= column + 2; x++) {
      const ey = Math.min(y - top, end - 1 - y), ex = Math.min(x - (column - 2), column + 2 - x);
      if (ex + ey < 1) continue;
      dot(brush, x, y, ex === 0 || ey === 0 ? OUTLINE : RAIL[x - column + 1]);
    }
  }
}

/**
 * The amber from the foot of the rail up to the knob, the knob with its two grooves and its front face in three rows,
 * the ring of the focus around it, and the value under the rail.
 * @param {Brush} brush
 * @param {Fader} fader
 */
function knob(brush, { column, top, foot, rise, value, focused }) {
  const end = foot - 1, middle = Math.round(top + 5 + (1 - rise) * (end - top - 11));
  for (let y = middle + 6; y < end - 1; y++) AMBER.forEach((color, i) => dot(brush, column - 1 + i, y, color));
  const box = { x0: column - 9, y0: middle - 5, x1: column + 10, y1: middle + 6 };
  knobShadow(brush, box);
  bevel(brush, box, KNOB.face, KNOB.light, KNOB.shade);
  for (let x = box.x0 + 3; x < box.x1 - 3; x++) {
    for (const y of [box.y0 + 2, middle]) {
      dot(brush, x, y, KNOB.groove);
      dot(brush, x, y + 1, KNOB.light);
    }
  }
  for (let x = box.x0 + 1; x < box.x1 - 2; x++) KNOB.front.forEach((color, i) => dot(brush, x, box.y0 + 7 + i, color));
  KNOB.edge.forEach((color, i) => dot(brush, box.x1 - 2, box.y0 + 7 + i, color));
  if (focused) {
    for (let x = box.x0 - 1; x <= box.x1; x++) {
      for (let y = box.y0 - 1; y <= box.y1; y++) {
        if (x === box.x0 - 1 || x === box.x1 || y === box.y0 - 1 || y === box.y1) dot(brush, x, y, FOCUS);
      }
    }
  }
  write(brush, value, TINY, Math.round(column + 0.5 - (advance(value, TINY) - 1) / 2), foot + 8, VALUE);
}

/** @param {number} color */
const darker = (color) =>
  rgb(((color & 255) * DIM) | 0, (((color >> 8) & 255) * DIM) | 0, (((color >> 16) & 255) * DIM) | 0, color >>> 24);

/** @param {number} color */
const same = (color) => color;

/**
 * The amber face in a box of the window, 2 cells in from its edges and 20 rows high, with the middle column and the
 * row of the arc at each column it takes, counted from the face. The arc reaches as far as the width lets it, from 9
 * to 15 columns each side of the 5 at its top.
 * @param {Box} box
 */
function faceIn({ x0, y0, x1 }) {
  const left = x0 + 2, right = x1 - 2, top = y0 + 2, width = right - left, middle = Math.floor(width / 2);
  const reach = Math.max(9, Math.min(15, width - 3 - middle));
  /** @type {Map<number, number>} */
  const arc = new Map();
  for (let x = middle - 2; x <= middle + 2; x++) arc.set(x, ARC_TOP);
  let low = middle - 2, high = middle + 2;
  ARCS[reach].forEach((run, i) => {
    for (let k = 0; k < run; k++) {
      arc.set(low - 1 - k, ARC_TOP + 1 + i);
      arc.set(high + 1 + k, ARC_TOP + 1 + i);
    }
    low -= run;
    high += run;
  });
  /** @param {number} x */
  const row = (x) => /** @type {number} */ (arc.get(x));
  return { left, right, top, bottom: top + FACE_ROWS, middle, stretch: reach / 15, arc, row, end: high };
}

/**
 * The dark box of a meter with its hard shadow and its corners in steps of 2, the face with its light on top and its
 * edges, the arc with its last 4 columns in the red zone and a darker red under them, the lamp of the peak past it,
 * the marks of -40, -20 and -10 with their figures, a short mark each side of -20, and the name on the band under the
 * face. A muted meter is darker, but for its box and its name, and its name is red.
 * @param {Brush} brush
 * @param {Box} box
 * @param {string} name
 * @param {boolean} muted
 */
function face(brush, box, name, muted) {
  const { x0, y0, x1, y1 } = box;
  const { left, right, top, bottom, middle, stretch, arc, row, end } = faceIn(box);
  const tone = muted ? darker : same;
  boxShadow(brush, x0, y0, x1, y1, 1, 1, 2);
  bevel(brush, box, VU.band, VU.bandLight, VU.bandShade, 2);
  for (let y = top; y < bottom; y++) {
    for (let x = left; x < right; x++) {
      const ex = Math.min(x - left, right - 1 - x), ey = Math.min(y - top, bottom - 1 - y);
      if (ex + ey < 1) continue;
      const color = y === top || x === left ? VU.faceTop
        : y === bottom - 1 || x === right - 1 ? VU.faceBottom
        : y <= top + 1 ? VU.faceLight : VU.face;
      dot(brush, x, y, tone(color));
    }
  }
  const zone = end - 4;
  for (const [x, y] of arc) dot(brush, left + x, top + y, tone(x < zone ? VU.arc : VU.zone));
  for (let x = zone; x < end; x++) dot(brush, left + x, top + row(x) + 1, tone(VU.zoneEdge));
  const peak = { x: left + end + 1, y: top + row(end) - 4 };
  dot(brush, peak.x, peak.y, tone(VU.peak));
  dot(brush, peak.x + 1, peak.y, tone(VU.zone));
  dot(brush, peak.x, peak.y + 1, tone(VU.zone));
  dot(brush, peak.x + 1, peak.y + 1, tone(VU.zoneEdge));
  const three = Math.round(10 * stretch) >= 8, apart = Math.round(10 * stretch) + (three ? 1 : 0);
  /**
   * @param {number} x
   * @param {string} figures
   */
  const mark = (x, figures) => {
    const y = row(x), dx = x - middle, out = dx / Math.hypot(dx, y + 0.5 - ARC_FROM_ROW);
    const lean = Math.abs(out) > 0.3 ? Math.sign(out) : 0;
    dot(brush, left + x, top + y - 1, tone(VU.arc));
    dot(brush, left + x + lean, top + y - 2, tone(VU.arc));
    if (!figures) return;
    const from = left + Math.round(x + lean + 0.5 - (advance(figures, TINY) - 1) / 2), above = top + y - 8;
    write(brush, figures, TINY, from, above + 5, tone(VU.figures));
    dot(brush, from - 3, above + 2, tone(VU.figures));
    dot(brush, from - 2, above + 2, tone(VU.figures));
  };
  mark(middle - apart, "40");
  mark(middle, three ? "20" : "");
  mark(middle + apart, "10");
  if (three) for (const x of [middle - 4, middle + 4]) dot(brush, left + x, top + row(x) - 1, tone(VU.arc));
  const text = name.toUpperCase(), width = advance(text, NAME) - 1;
  const baseline = bottom + Math.ceil((y1 - 2 - bottom - NAME_ROWS) / 2) + NAME_ROWS;
  write(brush, text, NAME, Math.round((x0 + x1 - width) / 2), baseline, muted ? VU.nameMuted : VU.name);
}

/**
 * The angle of the needle on the face, in degrees from upright, for a level in dBFS from -40 to 0.
 * @param {number} level
 */
function pointing(level) {
  const next = SCALE.findIndex(([at]) => level <= at);
  const [[from, fromAngle], [to, toAngle]] = [SCALE[next - 1], SCALE[next]];
  return fromAngle + ((toAngle - fromAngle) * (level - from)) / (to - from);
}

/**
 * The cells a sampled line crosses, each once, with no cell that only turns a corner.
 * @param {readonly [number, number][]} points
 */
function path(points) {
  /** @type {[number, number][]} */
  const crossed = [];
  for (const [x, y] of points) {
    const last = crossed.at(-1), column = Math.floor(x), line = Math.floor(y);
    if (!last || last[0] !== column || last[1] !== line) crossed.push([column, line]);
  }
  /** @type {[number, number][]} */
  const kept = [];
  crossed.forEach((here, i) => {
    const before = kept.at(-1), after = crossed[i + 1];
    const turn = before && after && Math.abs(before[0] - after[0]) === 1 && Math.abs(before[1] - after[1]) === 1;
    if (turn && (here[0] === before[0] || here[1] === before[1])) return;
    kept.push(here);
  });
  return kept;
}

/**
 * The needle of a meter at an angle of the piece, which spreads -50 to 0 dBFS over -50 to 50 degrees, turned to the
 * scale of the face, from its pivot to 1 cell past the arc. Under -41 dBFS it rests, lying in steps of 2 and 3 past
 * -40, short of the arc. Then the pivot: a dome of 5 and 3 cells on the bottom of the face.
 * @param {Brush} brush
 * @param {Box} box
 * @param {number} angle
 * @param {boolean} muted
 */
function needle(brush, box, angle, muted) {
  const { left, top, bottom, middle, stretch, arc } = faceIn(box);
  const tone = muted ? darker : same;
  const level = -50 + 50 * Math.pow(Math.min(1, Math.max(0, (angle + 50) / 100)), 1 / 1.6);
  const pivot = { x: left + middle + 0.5, y: top + PIVOT_ROW };
  const turn = (pointing(Math.max(-40, level)) * Math.PI) / 180;
  const tip = {
    x: pivot.x + stretch * ARC_RADIUS * Math.sin(turn),
    y: top + ARC_FROM_ROW - ARC_RADIUS * Math.cos(turn),
  };
  const resting = level < -41;
  const length = Math.hypot(tip.x - pivot.x, tip.y - pivot.y) + 1.2 - (resting ? 1.5 : 0);
  const lean = resting ? -Math.atan(2.5) : Math.atan2(tip.x - pivot.x, -(tip.y - pivot.y));
  /** @type {[number, number][]} */
  const points = [];
  for (let q = 0; q <= length + 1e-9; q += 0.1) {
    points.push([pivot.x + q * Math.sin(lean), pivot.y - q * Math.cos(lean)]);
  }
  const cells = path(points);
  /** @param {[number, number]} cell */
  const near = ([x, y]) => [-1, 0, 1].some((dx) => [-1, 0, 1].some((dy) => arc.get(x - left + dx) === y - top + dy));
  while (resting && cells.length > 2 && near(/** @type {[number, number]} */ (cells.at(-1)))) cells.pop();
  for (const [x, y] of cells) dot(brush, x, y, tone(OUTLINE));
  const dome = left + middle;
  for (let k = 0; k < 2; k++) {
    for (let x = dome - 2 + k; x <= dome + 2 - k; x++) {
      dot(brush, x, bottom - 1 - k, tone(x === dome - 2 + k ? VU.bandLight : VU.band));
    }
  }
}

/**
 * The box of each meter in the window of the meters, in the cells of `origin`, 4 cells apart and in the middle, with
 * the element of the meter. None while the meters have no layer of needles, or while a face and its name do not fit
 * in the height of the window, as when the piece.css sets the meters beside Mute voice.
 * @param {HTMLElement} piece
 * @param {DOMRect} origin
 */
function windows(piece, origin) {
  const strip = piece.querySelector(".meters:has(> .needles)");
  if (!strip) return [];
  const { x0, y0, x1, y1 } = rel(/** @type {HTMLElement} */ (strip), origin);
  if (y1 - y0 < ROOM) return [];
  const meters = /** @type {NodeListOf<HTMLElement>} */ (strip.querySelectorAll(".meter"));
  const width = Math.floor((x1 - x0 - GAP * (meters.length - 1)) / meters.length);
  const first = x0 + Math.floor((x1 - x0 - width * meters.length - GAP * (meters.length - 1)) / 2);
  return [...meters].map((meter, i) => {
    const left = first + i * (width + GAP);
    return { meter, box: { x0: left, y0, x1: left + width, y1 } };
  });
}

/**
 * @param {HTMLElement} piece
 * @returns {Sheet}
 */
export function mixer(piece) {
  return (brush) => {
    const origin = piece.getBoundingClientRect();
    /**
     * @param {Element} element
     * @returns {Box}
     */
    const cells = (element) => {
      const box = element.getBoundingClientRect();
      return {
        x0: Math.round((box.left - origin.left) / CELL),
        y0: Math.round((box.top - origin.top) / CELL),
        x1: Math.round((box.right - origin.left) / CELL),
        y1: Math.round((box.bottom - origin.top) / CELL),
      };
    };
    /** @type {Fader[]} */
    const faders = [...piece.querySelectorAll("input")].map((range) => {
      const { x0, y0, x1, y1 } = cells(range);
      const shown = /** @type {HTMLOutputElement} */ (piece.querySelector(`output[for="${range.id}"]`));
      const rise = (Number(range.value) - Number(range.min)) / (Number(range.max) - Number(range.min));
      const focused = range.matches(":focus-visible");
      return { column: Math.round((x0 + x1) / 2), top: y0, foot: y1, rise, value: shown.value, focused };
    });
    const values = faders.map(({ column, foot }) => ({ x0: column - 9, y0: foot + 3, x1: column + 10, y1: foot + 10 }));
    const texts = [...piece.querySelectorAll("label, p")].map(cells).map((box) => ({ ...box, x0: box.x0 - 2, x1: box.x1 + 2 }));
    const under = cells(/** @type {Element} */ (piece.querySelector(".auto-level"))).y0;
    const split = Math.floor((Math.max(...faders.map(({ foot }) => foot + 8)) + under) / 2);
    const width = brush.width - SHADE, height = brush.height - SHADE;
    wallShadow(brush, width, height);
    panel(brush, width, height, split, [...texts, ...values]);
    for (const [x, y] of [[3, 3], [width - 8, 3], [3, height - 8], [width - 8, height - 8]]) screw(brush, x, y);
    for (const { meter, box } of windows(piece, origin)) {
      face(brush, box, /** @type {string} */ (meter.dataset.name), meter.hasAttribute("data-muted"));
    }
    for (const fader of faders) {
      rail(brush, fader);
      knob(brush, fader);
    }
  };
}

/**
 * The angle the piece turned the needle of a meter to, in steps of half a degree.
 * @param {HTMLElement} meter
 */
function turned(meter) {
  const { a, b } = new DOMMatrixReadOnly(/** @type {HTMLElement} */ (meter.querySelector(".needle")).style.transform);
  return Math.round((Math.atan2(b, a) * 360) / Math.PI) / 2;
}

/**
 * Lays the layer of the needles in the window of the meters of the piece and gives each meter the name its face
 * shows. The layer paints again each time the piece turns a needle or mutes the voice, and when the window changes
 * size; it hides while the faces do not fit, and the meters of the piece show instead.
 * @param {HTMLElement} piece
 * @param {readonly string[]} names
 */
export function dressMeters(piece, names) {
  const strip = /** @type {HTMLElement} */ (piece.querySelector(".meters"));
  const meters = /** @type {NodeListOf<HTMLElement>} */ (strip.querySelectorAll(".meter"));
  const layer = Object.assign(document.createElement("span"), { className: "needles" });
  meters.forEach((meter, i) => {
    meter.dataset.name = names[i];
  });
  strip.append(layer);
  const draw = () => {
    layer.hidden = !windows(piece, strip.getBoundingClientRect()).length;
    if (layer.hidden) return;
    paint(layer, (brush) => {
      for (const { meter, box } of windows(piece, strip.getBoundingClientRect())) {
        needle(brush, box, turned(meter), meter.hasAttribute("data-muted"));
      }
    });
  };
  const watcher = new MutationObserver(draw);
  for (const meter of meters) {
    watcher.observe(meter, { attributeFilter: ["data-muted"] });
    watcher.observe(/** @type {HTMLElement} */ (meter.querySelector(".needle")), { attributeFilter: ["style"] });
  }
  new ResizeObserver(draw).observe(strip);
  draw();
}
