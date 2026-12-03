/**
 * The mixing desk of v0.7.0 under the real elements of the mix piece: the brushed metal panel with its four screws,
 * its shadow on the wall and the groove between the faders and the automatic volume, and each fader upright, with the
 * marks on both sides, the dark rail with the amber rising from its foot, the cream knob, the ring of the keyboard
 * focus and the value under it.
 * It reads where the piece put each element when it draws: the rail runs the length of the range, which the piece.css
 * stands upright, and the value is the text of its output. The labels, the buttons and the text stay in the HTML;
 * the labels and the text sit over smooth metal.
 * The canvas holds no cell past the piece, so the panel leaves its last cells, right and below, to its shadow.
 */

import { CELL, OUTLINE, SHADOW, SHADOW_SOFT, dot, rgb } from "../engine.js";
import { advance, write } from "../letters.js";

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
 * A box with an outline, its corners cut by one cell, the light on its top and left and the shade on its bottom and
 * right.
 * @param {Brush} brush
 * @param {Box} box
 * @param {number} face
 * @param {number} light
 * @param {number} shade
 */
function bevel(brush, { x0, y0, x1, y1 }, face, light, shade) {
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const dx = Math.min(x - x0, x1 - 1 - x), dy = Math.min(y - y0, y1 - 1 - y);
      if (dx + dy < 1) continue;
      if (dx + dy === 1 || dx === 0 || dy === 0) {
        dot(brush, x, y, OUTLINE);
        continue;
      }
      const lit = x - x0 === 1 || y - y0 === 1 || (dx + dy === 2 && x - x0 < 3 && y - y0 < 3);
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
    for (const fader of faders) {
      rail(brush, fader);
      knob(brush, fader);
    }
  };
}
