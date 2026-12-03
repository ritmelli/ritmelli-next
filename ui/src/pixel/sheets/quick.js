/**
 * The quick sounds of the shelf in the wooden box of v0.7.0, under the real buttons of the section: the box with its
 * shadow on the wall, the frame of wood with its grain and its stitching, the dark panel, the four brass corners with
 * their rivets, the title, and each quick sound as a pad of a controller in one of nine colors, in turn, over a cream
 * plate for its name. A pad is lit while its button has data-playing. The cells left in the last row of three hold dim
 * pads with no sound.
 * It reads where the piece put each element when it draws: the face of a pad is the lamp of its button, and its plate
 * is the title of its button. The names, the title and the buttons stay in the HTML.
 * The title writes with letters 9 cells high, the p 2 more below its line, and only those of its two texts: a missing
 * letter leaves a blank.
 * The canvas holds no cell past the section, so the box leaves its last cells, right and below, to its shadow.
 */

import { CELL, OUTLINE, OUTLINE_SOFT, SHADOW, SHADOW_SOFT, dot, rgb } from "../engine.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @typedef {{x0: number, y0: number, x1: number, y1: number}} Box */
/**
 * @typedef {{groove: number, shade: number, base: number, middle: number, ring: number, glow: number | null,
 *   rim: number, rimInner: number, rimLow: number, rimLowInner: number, shine: number}} Tones
 */
/** @typedef {{face: number, light: number, shade: number, right: number}} PlateColors */

const SHADE = 2;
const FRAME = 7;
const CORNER = 13;
const CORNER_WIDTH = 5;
const STITCH_ROW = 3;
const TITLE_BASELINE = FRAME + 15;
const COLUMNS = 3;
const DROP = rgb(34, 20, 12);
const WHITE = rgb(255, 255, 255);
const PANEL = { face: rgb(71, 35, 26), shade: rgb(34, 20, 12), shade2: rgb(50, 25, 18), light: rgb(94, 52, 32) };
const WOOD = {
  highlight: rgb(232, 160, 100),
  dark: rgb(92, 42, 18),
  face: rgb(150, 74, 38),
  faceShade: rgb(124, 58, 30),
  recess: rgb(104, 48, 24),
  grain: rgb(166, 86, 46),
  grainShade: rgb(110, 51, 26),
  knot: rgb(82, 36, 18),
  knotShade: rgb(100, 46, 24),
};
const STITCH = rgb(236, 212, 168);
const HOLE = rgb(92, 42, 18);
/** @type {Readonly<Record<string, number>>} */
const BRASS = {
  l: rgb(255, 234, 150),
  p: rgb(246, 212, 120),
  w: rgb(255, 250, 205),
  m: rgb(222, 170, 70),
  s: rgb(166, 108, 34),
  d: rgb(116, 72, 22),
};
const RIVET = ["mwm", "lps", "msd"];
/** @type {PlateColors} */
const PLATE = { face: rgb(239, 229, 208), light: rgb(250, 243, 228), shade: rgb(204, 168, 116), right: rgb(224, 206, 174) };
/** @type {PlateColors} */
const EMPTY_PLATE = { face: rgb(76, 64, 52), light: rgb(90, 78, 64), shade: rgb(62, 51, 44), right: rgb(68, 57, 46) };
/** @type {Tones} */
const EMPTY_PAD = {
  groove: rgb(34, 26, 22),
  shade: rgb(44, 35, 30),
  base: rgb(50, 40, 34),
  middle: rgb(50, 40, 34),
  ring: rgb(50, 40, 34),
  glow: null,
  rim: rgb(104, 90, 80),
  rimInner: rgb(80, 68, 60),
  rimLow: rgb(44, 35, 30),
  rimLowInner: rgb(62, 51, 44),
  shine: rgb(138, 124, 114),
};
const PAD_COLORS = [
  rgb(242, 210, 30),
  rgb(56, 200, 58),
  rgb(47, 211, 224),
  rgb(224, 44, 52),
  rgb(146, 64, 226),
  rgb(47, 107, 224),
  rgb(222, 82, 214),
  rgb(255, 138, 28),
  rgb(154, 205, 50),
];
const TITLE = rgb(252, 242, 220);
const TITLE_LOWER = rgb(232, 210, 172);

/** @type {Readonly<Record<string, readonly string[]>>} */
const LETTERS = {
  S: [".######", "##.....", "##.....", "##.....", ".#####.", ".....##", ".....##", ".....##", "######."],
  Q: [".####.", "##..##", "##..##", "##..##", "##..##", "######", "##.##.", "##.##.", ".#####"],
  a: ["......", "......", ".####.", "....##", ".#####", "##..##", "##..##", "##..##", ".#####"],
  c: [".....", ".....", ".####", "##...", "##...", "##...", "##...", "##...", ".####"],
  d: ["....##", "....##", ".#####", "##..##", "##..##", "##..##", "##..##", "##..##", ".#####"],
  i: ["##", "..", "##", "##", "##", "##", "##", "##", "##"],
  k: ["##...", "##...", "##.##", "####.", "####.", "###..", "####.", "####.", "##.##"],
  n: ["......", "......", "#####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##"],
  o: ["......", "......", ".####.", "##..##", "##..##", "##..##", "##..##", "##..##", ".####."],
  p: ["......", "......", "#####.", "##..##", "##..##", "##..##", "##..##", "##..##", "#####.", "##....", "##...."],
  r: ["......", "......", "##.###", "###...", "##....", "##....", "##....", "##....", "##...."],
  s: ["......", "......", ".#####", "##....", "##....", ".####.", "....##", "....##", "#####."],
  u: ["......", "......", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".#####"],
};
/** @type {Readonly<Record<string, string>>} */
const ACCENTED = { "á": "a" };
const ACUTE = ["..##", ".##."];
const MISSING = ["..."];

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
 * @param {number} color
 * @returns {[number, number, number]}
 */
function toHsl(color) {
  const r = (color & 255) / 255, g = ((color >> 8) & 255) / 255, b = ((color >> 16) & 255) / 255;
  const most = Math.max(r, g, b), least = Math.min(r, g, b), l = (most + least) / 2;
  let h = 0, s = 0;
  if (most !== least) {
    const d = most - least;
    s = l > 0.5 ? d / (2 - most - least) : d / (most + least);
    h = 60 * (most === r ? (g - b) / d + (g < b ? 6 : 0) : most === g ? (b - r) / d + 2 : (r - g) / d + 4);
  }
  return [h, s, l];
}

/**
 * @param {number} h
 * @param {number} s
 * @param {number} l
 */
function fromHsl(h, s, l) {
  h = ((h % 360) + 360) % 360;
  s = Math.min(1, Math.max(0, s));
  l = Math.min(1, Math.max(0, l));
  const a = s * Math.min(l, 1 - l);
  /** @param {number} n */
  const channel = (n) => {
    const k = (n + h / 30) % 12;
    return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))));
  };
  return rgb(channel(0), channel(8), channel(4));
}

/** @param {number} color */
function lightness(color) {
  /** @param {number} v */
  const linear = (v) => {
    v /= 255;
    return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  };
  const y = 0.2126 * linear(color & 255) + 0.7152 * linear((color >> 8) & 255) + 0.0722 * linear((color >> 16) & 255);
  return y > 0.008856 ? 116 * Math.cbrt(y) - 16 : 903.3 * y;
}

/**
 * @param {number} h
 * @param {number} target
 * @param {number} most
 */
function toward(h, target, most) {
  const d = ((target - h + 540) % 360) - 180;
  return h + Math.sign(d) * Math.min(Math.abs(d), most);
}

/**
 * The tones of a pad from its color: a lighter tone turns its hue toward yellow, a darker one away from it.
 * @param {number} color
 * @param {boolean} lit
 * @returns {Tones}
 */
function tones(color, lit) {
  const [h, s, l] = toHsl(color), up = lit ? 0.12 : 0;
  /**
   * @param {number} dh
   * @param {number} ds
   * @param {number} dl
   */
  const tone = (dh, ds, dl) => fromHsl(toward(h, dh >= 0 ? 60 : 240, Math.abs(dh)), s + ds, l + dl + up);
  const start = lightness(tone(0, 0, 0));
  /** @param {number} rise */
  const step = (rise) => {
    let k = 0;
    while (k < 0.4 && lightness(tone(4, 0.06, k)) - start < rise) k += 0.005;
    return tone(4, 0.06, k);
  };
  const pale = start > 75;
  return {
    groove: tone(-14, -0.04, -0.17),
    shade: tone(-8, 0, -0.07),
    base: tone(0, 0, 0),
    middle: step(pale ? 11 : 6),
    ring: step(pale ? 6 : 3),
    glow: lit ? tone(10, 0.12, 0.13) : null,
    rim: tone(12, 0.1, 0.27),
    rimInner: tone(8, 0.08, 0.15),
    rimLow: tone(-8, 0, -0.07),
    rimLowInner: tone(5, 0.05, 0.07),
    shine: lit ? WHITE : tone(14, 0.1, 0.36),
  };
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
 * Whether the cell along a side of the frame is in one of the dark streaks of its recess, 3 to 8 cells long, one
 * every 15 to 30.
 * @param {number} side
 * @param {number} along
 * @param {number} length
 */
function knot(side, along, length) {
  const end = length - CORNER - 2;
  for (let n = 1, start = CORNER + 2 + Math.floor(grain(side, 0, 31) * 8); start < end; n++) {
    const run = 3 + Math.floor(grain(side, n, 32) * 6);
    if (along >= start && along < Math.min(start + run, end)) return true;
    start += run + 15 + Math.floor(grain(side, n, 33) * 16);
  }
  return false;
}

/**
 * The frame: the outline, a row of light on the top and left or of shade on the bottom and right, the wood with its
 * grain, the recess and the inner outline; then the stitching on the third cell of the wood, which stops short of the
 * corners.
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 */
function frame(brush, width, height) {
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const ex = Math.min(x, width - 1 - x), ey = Math.min(y, height - 1 - y), d = Math.min(ex, ey);
      if (ex + ey < 2 || d >= FRAME) continue;
      const across = ey <= ex, along = across ? x : y, far = across ? y > height / 2 : x > width / 2;
      const length = across ? width : height;
      let color;
      if (ex + ey === 2 || d === 0) color = OUTLINE;
      else if (d === FRAME - 1) color = OUTLINE_SOFT;
      else if (d === 1) color = far ? WOOD.dark : WOOD.highlight;
      else if (d === FRAME - 2) {
        color = far ? WOOD.faceShade : WOOD.recess;
        if (knot((across ? 1 : 2) + (far ? 2 : 0), along, length)) color = far ? WOOD.knotShade : WOOD.knot;
      } else if (d === FRAME - 3) color = far ? WOOD.faceShade : WOOD.face;
      else {
        color = far ? WOOD.faceShade : WOOD.face;
        const run = Math.floor((along + d * 11) / 23);
        const at = (along + d * 11 + Math.floor(grain(d, run, 7) * 9)) % 23, long = 3 + Math.floor(grain(d, run, 6) * 4);
        const streak = d === 2 && along > CORNER + 1 && along < length - CORNER - 2 && grain(d, run, across ? 3 : 4) < 0.45;
        if (streak && at >= 3 && at < 3 + long) color = far ? WOOD.grainShade : WOOD.grain;
      }
      dot(brush, x, y, color);
    }
  }
  const first = CORNER + 1;
  /**
   * @param {number} count
   * @param {(at: number, color: number, sunk: boolean) => void} each
   */
  const stitches = (count, each) => {
    const n = Math.floor((count + 1) / 5), offset = Math.floor((count - (5 * n - 1)) / 2);
    for (let i = 0; i < n; i++) {
      for (let t = 1; t <= 3; t++) each(first + offset + 5 * i + t, STITCH, true);
      each(first + offset + 5 * i + 4, HOLE, false);
    }
  };
  stitches(width - 2 * first, (x, color, sunk) => {
    dot(brush, x, STITCH_ROW, color);
    dot(brush, x, height - 1 - STITCH_ROW, color);
    if (sunk) {
      dot(brush, x, STITCH_ROW + 1, WOOD.recess);
      dot(brush, x, height - STITCH_ROW, WOOD.dark);
    }
  });
  stitches(height - 2 * first, (y, color, sunk) => {
    dot(brush, STITCH_ROW, y, color);
    dot(brush, width - 1 - STITCH_ROW, y, color);
    if (sunk) {
      dot(brush, STITCH_ROW + 1, y, WOOD.recess);
      dot(brush, width - STITCH_ROW, y, WOOD.dark);
    }
  });
}

/**
 * The dark panel inside the frame, sunk: the shade of the frame on its top and left, a light row on its bottom and
 * right.
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 */
function panel(brush, width, height) {
  for (let y = FRAME; y < height - FRAME; y++) {
    for (let x = FRAME; x < width - FRAME; x++) {
      let color = PANEL.face;
      if (y === FRAME || x === FRAME) color = PANEL.shade;
      else if (y === FRAME + 1 || x === FRAME + 1) color = PANEL.shade2;
      else if (y === height - FRAME - 1 || x === width - FRAME - 1) color = PANEL.light;
      dot(brush, x, y, color);
    }
  }
}

/**
 * A brass corner: an L with a slanted inner edge and two rivets, lit from the top left in any corner, and its shadow
 * on the wood.
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 * @param {number} sx
 * @param {number} sy
 */
function corner(brush, width, height, sx, sy) {
  /** @param {number} i */
  const column = (i) => (sx < 0 ? i : width - 1 - i);
  /** @param {number} j */
  const row = (j) => (sy < 0 ? j : height - 1 - j);
  const cells = new Set();
  for (let j = 0; j < CORNER; j++) {
    for (let i = 0; i < CORNER; i++) if (i + j >= 2 && i + j <= CORNER - 1 + CORNER_WIDTH) cells.add(`${column(i)},${row(j)}`);
  }
  /**
   * @param {number} x
   * @param {number} y
   */
  const has = (x, y) => cells.has(`${x},${y}`);
  for (let j = -1; j <= CORNER; j++) {
    for (let i = -1; i <= CORNER; i++) {
      const x = column(i), y = row(j);
      if (!has(x, y) && has(x - 1, y - 1)) dot(brush, x, y, SHADOW_SOFT);
    }
  }
  for (const cell of cells) {
    const [x, y] = cell.split(",").map(Number);
    const edge = !has(x - 1, y) || !has(x + 1, y) || !has(x, y - 1) || !has(x, y + 1);
    const lit = !has(x, y - 2) || !has(x - 2, y), shaded = !has(x, y + 2) || !has(x + 2, y);
    let color = BRASS.m;
    if (edge) color = OUTLINE;
    else if (lit && !shaded) color = BRASS.l;
    else if (lit) color = BRASS.p;
    else if (shaded) color = BRASS.s;
    dot(brush, x, y, color);
  }
  for (const [i, j] of [[3, 6], [6, 3]]) {
    const x = Math.min(column(i), column(i + 2)), y = Math.min(row(j), row(j + 2));
    RIVET.forEach((line, b) => [...line].forEach((tone, a) => dot(brush, x + a, y + b, BRASS[tone])));
  }
}

/** @param {string} letter */
function glyph(letter) {
  return LETTERS[Object.hasOwn(ACCENTED, letter) ? ACCENTED[letter] : letter] ?? MISSING;
}

/** @param {string} text */
function titleWidth(text) {
  return [...text].reduce((cells, letter, i) => cells + (letter === " " ? 4 : glyph(letter)[0].length) + (i ? 1 : 0), 0);
}

/**
 * @param {Brush} brush
 * @param {readonly string[]} rows
 * @param {number} x
 * @param {number} y
 * @param {number} color
 */
function stamp(brush, rows, x, y, color) {
  rows.forEach((cells, j) => {
    [...cells].forEach((bit, i) => {
      if (bit === "#") dot(brush, x + i, y + j, color);
    });
  });
}

/**
 * The title, with its shadow below and to the right, its outline, and a second tone on its lower rows.
 * @param {Brush} brush
 * @param {string} text
 * @param {number} x
 */
function title(brush, text, x) {
  const top = TITLE_BASELINE - 9;
  /**
   * @param {number} color
   * @param {number} dx
   * @param {number} dy
   */
  const pass = (color, dx, dy) => {
    let pen = x + dx;
    for (const letter of text) {
      if (letter === " ") {
        pen += 5;
        continue;
      }
      const rows = glyph(letter);
      stamp(brush, rows, pen, top + dy, color);
      if (Object.hasOwn(ACCENTED, letter)) {
        stamp(brush, ACUTE, pen + Math.ceil((rows[0].length - ACUTE[0].length) / 2), top - 1 + dy, color);
      }
      pen += rows[0].length + 1;
    }
  };
  for (const [dx, dy] of [[1, 1], [2, 1], [1, 2], [2, 2]]) pass(DROP, dx, dy);
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) pass(OUTLINE, dx, dy);
  pass(TITLE, 0, 0);
  for (let y = TITLE_BASELINE - 4; y < TITLE_BASELINE + 3; y++) {
    for (let column = x; column < x + titleWidth(text) + 1; column++) {
      const at = y * brush.width + column;
      if (column >= 0 && y >= 0 && column < brush.width && y < brush.height && brush.cells[at] === TITLE) brush.cells[at] = TITLE_LOWER;
    }
  }
}

/**
 * A pad: an outline with cut corners, a rim of 2 lit on the top left, a groove all around, and the face with a round
 * shine in the middle and a shade of 1 on its bottom and right; then the streaks of light on the rim. Its shadow falls
 * one cell down and right.
 * @param {Brush} brush
 * @param {number} x0
 * @param {number} y0
 * @param {number} size
 * @param {Tones} tone
 */
function pad(brush, x0, y0, size, tone) {
  /**
   * @param {number} a
   * @param {number} b
   */
  const inside = (a, b) => a >= 0 && b >= 0 && a < size && b < size && Math.min(a, size - 1 - a) + Math.min(b, size - 1 - b) >= 3;
  for (let j = 1; j <= size; j++) {
    for (let i = 1; i <= size; i++) if (!inside(i, j) && inside(i - 1, j - 1)) dot(brush, x0 + i, y0 + j, DROP);
  }
  const middle = Math.floor((size - 1) / 2) - 1;
  for (let j = 0; j < size; j++) {
    for (let i = 0; i < size; i++) {
      const dx = Math.min(i, size - 1 - i), dy = Math.min(j, size - 1 - j), d = Math.min(dx, dy), upper = i + j < size - 1;
      if (dx + dy < 3) continue;
      let color;
      if (dx + dy === 3 || d === 0) color = OUTLINE;
      else if (d === 1 || dx + dy === 4) color = upper ? tone.rim : tone.rimLow;
      else if (d === 2 || dx + dy === 5) color = upper ? tone.rimInner : tone.rimLowInner;
      else if (d === 3 || dx + dy === 6) color = upper ? tone.shade : tone.groove;
      else if (i === size - 5 || j === size - 5) color = tone.shade;
      else {
        const q = Math.pow(Math.pow(Math.abs(i - middle), 3) + Math.pow(Math.abs(j - middle), 3), 1 / 3);
        color = tone.glow && q <= 2.6 ? tone.glow : q <= 4.8 ? tone.middle : q <= 5.8 ? tone.ring : tone.base;
      }
      dot(brush, x0 + i, y0 + j, color);
    }
  }
  for (let i = 4; i <= 8; i++) dot(brush, x0 + i, y0 + 1, tone.shine);
  for (let j = 4; j <= 6; j++) dot(brush, x0 + 1, y0 + j, tone.shine);
  dot(brush, x0 + 4, y0 + 5, tone.shine);
  dot(brush, x0 + 5, y0 + 4, tone.shine);
}

/**
 * The plate of a name: cut corners, the light on its top and left, the shade on its bottom, and its shadow one
 * cell down and right.
 * @param {Brush} brush
 * @param {Box} box
 * @param {PlateColors} colors
 */
function plate(brush, { x0, y0, x1, y1 }, colors) {
  /**
   * @param {number} x
   * @param {number} y
   */
  const inside = (x, y) => x >= x0 && x < x1 && y >= y0 && y < y1 && Math.min(x - x0, x1 - 1 - x) + Math.min(y - y0, y1 - 1 - y) >= 2;
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) if (!inside(x, y) && inside(x - 1, y - 1)) dot(brush, x, y, DROP);
  }
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const dx = Math.min(x - x0, x1 - 1 - x), dy = Math.min(y - y0, y1 - 1 - y);
      if (dx + dy < 2) continue;
      const lit = y === y0 + 1 || x === x0 + 1 || (dx + dy === 3 && x < (x0 + x1) / 2 && y < (y0 + y1) / 2);
      const shaded = y === y1 - 2 || (dx + dy === 3 && y > (y0 + y1) / 2);
      const edge = dx + dy === 2 || dx === 0 || dy === 0;
      dot(brush, x, y, edge ? OUTLINE : shaded ? colors.shade : lit ? colors.light : x === x1 - 2 ? colors.right : colors.face);
    }
  }
}

/**
 * @param {HTMLElement} section
 * @returns {Sheet}
 */
export function woodenBox(section) {
  return (brush) => {
    const origin = section.getBoundingClientRect();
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
    /**
     * @param {Element} parent
     * @param {string} selector
     */
    const part = (parent, selector) => /** @type {HTMLElement} */ (parent.querySelector(selector));
    const buttons = [...section.querySelectorAll(".sound")];
    const tall = Math.round(part(buttons[0], ".title").getBoundingClientRect().height / CELL);
    const pads = buttons.map((button, i) => {
      const { x0, y0, x1 } = cells(part(button, ".lamp"));
      const tone = tones(PAD_COLORS[i % PAD_COLORS.length], button.hasAttribute("data-playing"));
      return { x: x0, y: y0, size: x1 - x0, name: cells(part(button, ".title")).y0, tone, colors: PLATE };
    });
    const { y, size } = pads[pads.length - 1];
    const grid = cells(part(section, ".sounds"));
    for (let column = pads.length % COLUMNS || COLUMNS; column < COLUMNS; column++) {
      const x = Math.round(grid.x0 + (column * (grid.x1 - grid.x0 - size)) / (COLUMNS - 1));
      pads.push({ x, y, size, name: y + size + 2, tone: EMPTY_PAD, colors: EMPTY_PLATE });
    }
    const width = brush.width - SHADE, height = brush.height - SHADE;
    const text = part(section, "h2").textContent.trim();
    wallShadow(brush, width, height);
    frame(brush, width, height);
    panel(brush, width, height);
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) corner(brush, width, height, sx, sy);
    title(brush, text, Math.floor((width - titleWidth(text)) / 2));
    for (const each of pads) {
      pad(brush, each.x, each.y, each.size, each.tone);
      plate(brush, { x0: each.x, y0: each.name, x1: each.x + each.size, y1: each.name + tall }, each.colors);
    }
  };
}
