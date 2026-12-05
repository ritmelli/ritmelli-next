/**
 * The stompboxes of the voice effects on the desk, in the pixel art of v0.7.0, each one over its button: the enamel of
 * its look, with the outline, the bevel, the wall at its foot and its hard shadow; the four brass screws; the red LED,
 * lit while its effect is on; and its name in cream, in letters 3 cells wide and 7 high, on up to three lines, on a
 * plate in the tone of the enamel.
 * The button stays under the canvas, with the click, the focus, the state and the text: the piece.css hides the canvas
 * where the desk has no room for it, and elsewhere makes the button transparent once the canvas has data-drawn. The
 * sheet reads the name from the text of the button, lit from its aria-pressed, and the enamel from the look of its
 * effect in effects().
 * A stompbox is at least as high as its name needs in the narrowest stompbox, NARROWEST cells wide: the sheet puts
 * those rows in --rows, and where the canvas shows, the piece.css sets the minimum height from them; a row of the grid
 * takes the height of its tallest stompbox. The LED sits as high above the foot in every stompbox, and the name in the
 * middle of the room above it.
 * The voice changer pedal and an effect with no look keep their button as it is.
 * dress(root, effects) draws on the desk only, and again when a stompbox turns on or off or the list of effects
 * changes.
 * The canvas holds no cell past the button, so a stompbox leaves its last column and its last two rows to its shadow.
 */

import { OUTLINE, dot, paint, rgb } from "../engine.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @import { VoiceVoiceEffectOption } from "../../contract.js" */
/** @typedef {readonly number[]} Tone */
/** @typedef {[text: string, x: number, top: number]} Line */

const PEDAL = "voice-changer";
const NARROWEST = 44;
const NAME_TOP = 11;
const NAME_TO_LED = 5;
const LED_TO_FOOT = 16;
const WALL_ROWS = 4;
const CAP = 7;
const ACCENT = 3;
/** @type {Readonly<Record<number, number>>} */
const PITCH = { 1: 0, 2: 13, 3: 9 };
const OUTLINE_TONE = [26, 11, 4];
const CREAM = rgb(248, 236, 208);
const FELT_SHADOW = rgb(12, 5, 2, 128);
const SCREW = ["abc", "bxd", "cdd"];
/** @type {Readonly<Record<string, number>>} */
const BRASS = {
  a: rgb(255, 236, 170),
  b: rgb(230, 190, 96),
  c: rgb(182, 132, 48),
  d: rgb(112, 72, 24),
  x: rgb(70, 42, 14),
};
const SCREW_SHADOW = rgb(26, 11, 4, 89);
const LED_ON = {
  rim: rgb(168, 32, 15),
  body: rgb(255, 74, 28),
  shine: rgb(255, 230, 176),
  halo: rgb(255, 176, 112),
  shade: rgb(228, 70, 24),
  glow: rgb(255, 96, 52),
};
const LED_OFF = [rgb(150, 104, 96), rgb(84, 26, 22), rgb(64, 18, 15), rgb(42, 11, 9), rgb(104, 44, 38)];
const SIDES = [[1, 0], [-1, 0], [0, 1], [0, -1]];

/**
 * The letters of the names: 3 cells wide, 7 high, M and W 5, N and Q 4, I 1. An accented capital has its accent in 3
 * rows over the capital, and Ç its cedilla in 2 rows under the line.
 * @type {Readonly<Record<string, readonly string[]>>}
 */
const LETTERS = {
  A: [".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  B: ["##.", "#.#", "#.#", "##.", "#.#", "#.#", "##."],
  C: [".##", "#..", "#..", "#..", "#..", "#..", ".##"],
  D: ["##.", "#.#", "#.#", "#.#", "#.#", "#.#", "##."],
  E: ["###", "#..", "#..", "##.", "#..", "#..", "###"],
  F: ["###", "#..", "#..", "##.", "#..", "#..", "#.."],
  G: [".##", "#..", "#..", "#.#", "#.#", "#.#", ".##"],
  H: ["#.#", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  I: ["#", "#", "#", "#", "#", "#", "#"],
  J: ["..#", "..#", "..#", "..#", "..#", "#.#", ".#."],
  K: ["#.#", "#.#", "##.", "#..", "##.", "#.#", "#.#"],
  L: ["#..", "#..", "#..", "#..", "#..", "#..", "###"],
  M: ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
  N: ["#..#", "##.#", "##.#", "#.##", "#.##", "#..#", "#..#"],
  O: [".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  P: ["##.", "#.#", "#.#", "##.", "#..", "#..", "#.."],
  Q: [".##.", "#..#", "#..#", "#..#", "#..#", "#.#.", ".#.#"],
  R: ["##.", "#.#", "#.#", "##.", "#.#", "#.#", "#.#"],
  S: [".##", "#..", "#..", ".#.", "..#", "..#", "##."],
  T: ["###", ".#.", ".#.", ".#.", ".#.", ".#.", ".#."],
  U: ["#.#", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
  V: ["#.#", "#.#", "#.#", "#.#", "#.#", ".#.", ".#."],
  W: ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
  X: ["#.#", "#.#", ".#.", ".#.", ".#.", "#.#", "#.#"],
  Y: ["#.#", "#.#", "#.#", ".#.", ".#.", ".#.", ".#."],
  Z: ["###", "..#", "..#", ".#.", "#..", "#..", "###"],
  "0": [".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "1": [".#", "##", ".#", ".#", ".#", ".#", ".#"],
  "2": ["##.", "..#", "..#", ".#.", "#..", "#..", "###"],
  "3": ["##.", "..#", "..#", ".#.", "..#", "..#", "##."],
  "4": ["#.#", "#.#", "#.#", "###", "..#", "..#", "..#"],
  "5": ["###", "#..", "#..", "##.", "..#", "..#", "##."],
  "6": [".##", "#..", "#..", "##.", "#.#", "#.#", ".#."],
  "7": ["###", "..#", "..#", ".#.", ".#.", ".#.", ".#."],
  "8": [".#.", "#.#", "#.#", ".#.", "#.#", "#.#", ".#."],
  "9": [".#.", "#.#", "#.#", ".##", "..#", "..#", "##."],
  "-": ["..", "..", "..", "##", "..", "..", ".."],
  " ": [".", ".", ".", ".", ".", ".", "."],
  "'": ["#", "#", ".", ".", ".", ".", "."],
  ".": [".", ".", ".", ".", ".", ".", "#"],
  "Á": ["..#", ".#.", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "À": ["#..", ".#.", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "Â": [".#.", "#.#", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "Ã": [".##", "##.", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "É": ["..#", ".#.", "...", "###", "#..", "#..", "##.", "#..", "#..", "###"],
  "Ê": [".#.", "#.#", "...", "###", "#..", "#..", "##.", "#..", "#..", "###"],
  "Ó": ["..#", ".#.", "...", ".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "Ô": [".#.", "#.#", "...", ".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "Õ": [".##", "##.", "...", ".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "Ú": ["..#", ".#.", "...", "#.#", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
  "Ü": ["#.#", "...", "...", "#.#", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
  "Í": [".#", "#.", "..", "#.", "#.", "#.", "#.", "#.", "#.", "#."],
  "Ç": [".##", "#..", "#..", "#..", "#..", "#..", ".##", ".#.", "#.."],
};

/** @param {Tone} tone */
const rgbOf = (tone) => rgb(tone[0], tone[1], tone[2]);

/**
 * @param {Tone} a
 * @param {Tone} b
 * @param {number} t
 */
const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));

/**
 * @param {Tone} tone
 * @param {number} k
 */
const times = (tone, k) => tone.map((v) => Math.max(0, Math.min(255, Math.round(v * k))));

/**
 * @param {number} x
 * @param {number} y
 * @param {number} seed
 */
function speckle(x, y, seed) {
  const v = Math.sin(x * 127.1 + y * 311.7 + seed * 74.7) * 43758.5453;
  return v - Math.floor(v);
}

/** @param {string} id */
function seedOf(id) {
  let h = 7;
  for (const letter of id) h = (h * 31 + letter.charCodeAt(0)) | 0;
  return Math.abs(h) % 97;
}

/** @param {string} letter */
const glyph = (letter) => (Object.hasOwn(LETTERS, letter) ? LETTERS[letter] : LETTERS[" "]);

/** @param {readonly string[]} rows */
const accented = (rows) => rows.length - CAP === ACCENT;

/** @param {string} letter */
function advance(letter) {
  const rows = glyph(letter), from = accented(rows) ? ACCENT : 0;
  return Math.max(0, ...rows.slice(from, from + CAP).map((row) => row.lastIndexOf("#") + 1)) || rows[0].length;
}

/** @param {string} text */
const widthOf = (text) => Math.max(0, [...text].reduce((cells, letter) => cells + advance(letter) + 1, -1));

/**
 * The cells of a text whose capitals start at the row top.
 * @param {string} text
 * @param {number} x0
 * @param {number} top
 */
function cellsOf(text, x0, top) {
  /** @type {[number, number][]} */
  const cells = [];
  let x = x0;
  for (const letter of text) {
    const rows = glyph(letter), y0 = top - (accented(rows) ? ACCENT : 0);
    rows.forEach((row, j) => {
      for (let i = 0; i < row.length; i++) if (row[i] === "#") cells.push([x + i, y0 + j]);
    });
    x += advance(letter) + 1;
  }
  return cells;
}

/**
 * The name in capitals on the fewest lines, up to three, that fit in room cells, broken at a space, a hyphen or a soft
 * hyphen, with the lines as even as they can be; on one line when none fits.
 * @param {string} name
 * @param {number} room
 */
function lines(name, room) {
  const upper = name.toUpperCase();
  /** @param {string} text */
  const bare = (text) => text.replaceAll("\u00AD", "").trim();
  /** @type {number[]} */
  const cuts = [];
  for (let i = 0; i < upper.length; i++) if (" -\u00AD".includes(upper[i])) cuts.push(i);
  /** @param {number[]} at */
  const split = (at) => {
    const parts = [];
    let from = 0;
    for (const c of at) {
      parts.push(bare(upper.slice(from, c) + (upper[c] === " " ? "" : "-")));
      from = c + 1;
    }
    return [...parts, bare(upper.slice(from))];
  };
  const ways = [[[]], cuts.map((c) => [c]), cuts.flatMap((a, i) => cuts.slice(i + 1).map((b) => [a, b]))];
  for (const each of ways) {
    /** @type {string[] | null} */
    let best = null;
    let widest = Infinity;
    for (const at of each) {
      const parts = split(at), wide = Math.max(...parts.map(widthOf));
      if (parts.every(Boolean) && wide <= room && wide < widest) [best, widest] = [parts, wide];
    }
    if (best) return best;
  }
  return [bare(upper)];
}

/** @param {number} count */
const tallOf = (count) => PITCH[count] * (count - 1) + CAP;

/** @param {number} count */
const rowsOf = (count) => NAME_TOP + tallOf(count) - 1 + NAME_TO_LED + LED_TO_FOOT + 2;

/**
 * The enamel with its corners cut in a stair of three cells, the outline, the light on the top and the left edges and
 * the dark on the others, the wall at the foot, and the shadow on the felt, one cell to the right and two below.
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 * @param {Tone} enamel
 * @param {number} seed
 */
function body(brush, width, height, enamel, seed) {
  const light = rgbOf(mix(enamel, [255, 250, 236], 0.24)), dim = rgbOf(times(enamel, 0.56));
  const wall = rgbOf(times(enamel, 0.64)), seam = rgbOf(mix(enamel, OUTLINE_TONE, 0.5));
  /**
   * @param {number} x
   * @param {number} y
   */
  const inside = (x, y) =>
    x >= 0 && y >= 0 && x < width && y < height && Math.min(x, width - 1 - x) + Math.min(y, height - 1 - y) >= 4;
  for (let y = 0; y < height + 2; y++) {
    for (let x = 0; x < width + 1; x++) if (!inside(x, y) && inside(x - 1, y - 2)) dot(brush, x, y, FELT_SHADOW);
  }
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const ex = Math.min(x, width - 1 - x), ey = Math.min(y, height - 1 - y), edge = Math.min(ex, ey);
      if (ex + ey < 4) continue;
      const topLeft = ey <= ex ? y < height / 2 : x < width / 2;
      let color;
      if (edge === 0 || ex + ey === 4) color = OUTLINE;
      else if (edge === 1 || ex + ey === 5) color = topLeft ? light : dim;
      else if (y >= height - WALL_ROWS) color = y === height - WALL_ROWS ? seam : wall;
      else {
        const h = speckle(x, y, seed);
        color = rgbOf(times(enamel, (1.05 - (0.1 * y) / height) * (h < 0.07 ? 0.9 : h > 0.95 ? 1.08 : 1)));
      }
      dot(brush, x, y, color);
    }
  }
}

/**
 * @param {Brush} brush
 * @param {number} x0
 * @param {number} y0
 */
function screw(brush, x0, y0) {
  SCREW.forEach((row, j) => {
    [...row].forEach((code, i) => dot(brush, x0 + i, y0 + j, BRASS[code]));
  });
  dot(brush, x0 + 1, y0 + 3, SCREW_SHADOW);
  dot(brush, x0 + 2, y0 + 3, SCREW_SHADOW);
}

/**
 * @param {number} i
 * @param {number} j
 */
const bulb = (i, j) => i >= 0 && j >= 0 && i < 8 && j < 8 && Math.hypot(i - 3.5, j - 3.5) <= 4.1;

/**
 * The LED, 8 cells across. Out: the dark dome in its rim, with a gleam. Lit: the red bulb with its light, and the glow
 * around it in a checkerboard, kept off the letters of the name.
 * @param {Brush} brush
 * @param {number} x0
 * @param {number} y0
 * @param {boolean} on
 * @param {(x: number, y: number) => boolean} near
 */
function led(brush, x0, y0, on, near) {
  if (!on) {
    for (let j = 0; j < 8; j++) {
      for (let i = 0; i < 8; i++) {
        const dx = i - 3.5, dy = j - 3.5, r = Math.hypot(dx, dy);
        if (r > 4.1) continue;
        const gleam = (i === 2 && j === 2) || (i === 3 && j === 2) || (i === 2 && j === 3);
        const index = dx + dy > 2.6 ? 3 : dx + dy > 0.6 ? 2 : Math.hypot(dx + 0.5, dy + 0.5) < 1.2 ? 4 : 1;
        dot(brush, x0 + i, y0 + j, r > 3.2 ? OUTLINE : gleam ? LED_OFF[0] : LED_OFF[index]);
      }
    }
    return;
  }
  for (let j = -4; j < 12; j++) {
    for (let i = -4; i < 12; i++) {
      const r = Math.hypot(i - 3.5, j - 3.5);
      if (r > 4.1 && r <= 7.1 && (i + j) % 2 === 0 && !near(x0 + i, y0 + j)) dot(brush, x0 + i, y0 + j, LED_ON.glow);
    }
  }
  /**
   * @param {number} i
   * @param {number} j
   */
  const shine = (i, j) => (i === 2 || i === 3) && (j === 2 || j === 3);
  for (let j = 0; j < 8; j++) {
    for (let i = 0; i < 8; i++) {
      if (!bulb(i, j)) continue;
      const around = shine(i + 1, j) || shine(i - 1, j) || shine(i, j + 1) || shine(i, j - 1);
      const inner = shine(i, j) ? LED_ON.shine : around ? LED_ON.halo : i === 6 || j === 6 ? LED_ON.shade : LED_ON.body;
      dot(brush, x0 + i, y0 + j, Math.hypot(i - 3.5, j - 3.5) > 3.2 ? LED_ON.rim : inner);
    }
  }
}

/**
 * The lines of the name in cream on one plate: the letters, every cell around them, and the holes and the bays that
 * the plate closes around, so no cell of enamel is left inside it.
 * @param {Brush} brush
 * @param {Line[]} placed
 * @param {number} plate
 */
function nameplate(brush, placed, plate) {
  const W = brush.width;
  /**
   * @param {number} x
   * @param {number} y
   */
  const key = (x, y) => y * W + x;
  /** @type {Set<number>} */
  const letters = new Set();
  /** @type {Set<number>} */
  const block = new Set();
  for (const [text, x0, top] of placed) {
    for (const [x, y] of cellsOf(text, x0, top)) if (x >= 0 && x < W) letters.add(key(x, y));
  }
  for (const k of letters) {
    const x = k % W, y = (k - x) / W;
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) if (x + dx >= 0 && x + dx < W) block.add(key(x + dx, y + dy));
    }
  }
  /**
   * @param {number} x
   * @param {number} y
   */
  const held = (x, y) => x >= 0 && x < W && block.has(key(x, y));
  /** @param {(x: number, y: number) => boolean} closes */
  const close = (closes) => {
    /** @type {number[]} */
    const found = [];
    for (const k of block) {
      const x = k % W, y = (k - x) / W;
      for (const [i, j] of SIDES) {
        const k = key(x + i, y + j);
        if (x + i >= 0 && x + i < W && !block.has(k) && closes(x + i, y + j)) found.push(k);
      }
    }
    for (const k of found) block.add(k);
  };
  close((x, y) => SIDES.filter(([i, j]) => held(x + i, y + j)).length >= 3);
  close((x, y) => SIDES.every(([i, j]) => held(x + i, y + j)));
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (const k of block) {
    const x = k % W, y = (k - x) / W;
    [x0, x1, y0, y1] = [Math.min(x0, x), Math.max(x1, x), Math.min(y0, y), Math.max(y1, y)];
  }
  /** @type {Set<number>} */
  const out = new Set();
  /** @type {[number, number][]} */
  const queue = [];
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) {
      if ((x === x0 || x === x1 || y === y0 || y === y1) && !block.has(key(x, y))) {
        out.add(key(x, y));
        queue.push([x, y]);
      }
    }
  }
  for (let next = queue.pop(); next; next = queue.pop()) {
    for (const [i, j] of SIDES) {
      const x = next[0] + i, y = next[1] + j;
      if (x >= x0 && x <= x1 && y >= y0 && y <= y1 && !block.has(key(x, y)) && !out.has(key(x, y))) {
        out.add(key(x, y));
        queue.push([x, y]);
      }
    }
  }
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (!out.has(key(x, y))) block.add(key(x, y));
  for (const k of block) if (!letters.has(k)) dot(brush, k % W, (k - (k % W)) / W, plate);
  for (const k of letters) dot(brush, k % W, (k - (k % W)) / W, CREAM);
}

/**
 * @param {string} name
 * @param {Tone} enamel
 * @param {boolean} on
 * @param {number} seed
 * @returns {Sheet}
 */
function stompbox(name, enamel, on, seed) {
  return (brush) => {
    const width = brush.width - 1, height = brush.height - 2, middle = Math.round(width / 2);
    body(brush, width, height, enamel, seed);
    for (const [x, y] of [[3, 3], [width - 6, 3], [3, height - 10], [width - 6, height - 10]]) screw(brush, x, y);
    const shown = lines(name, width - 7), ledTop = height - LED_TO_FOOT;
    const first = NAME_TOP + Math.floor((ledTop - NAME_TO_LED - NAME_TOP + 1 - tallOf(shown.length)) / 2);
    const placed = shown.map((text, k) => {
      /** @type {Line} */
      const line = [text, Math.round(width / 2 - widthOf(text) / 2), first + k * PITCH[shown.length]];
      return line;
    });
    const near = new Set(placed.flatMap(([text, x, y]) => cellsOf(text, x, y)).flatMap(([x, y]) =>
      [-2, -1, 0, 1, 2].flatMap((dy) => [-2, -1, 0, 1, 2].map((dx) => `${x + dx},${y + dy}`))));
    led(brush, middle - 4, ledTop, on, (x, y) => near.has(`${x},${y}`));
    nameplate(brush, placed, rgbOf(mix(enamel, OUTLINE_TONE, 0.5)));
  };
}

/**
 * @param {HTMLElement} root
 * @param {() => readonly VoiceVoiceEffectOption[]} effects
 */
export function dress(root, effects) {
  if (!root.closest(".desk")) return;
  /** @type {WeakMap<HTMLButtonElement, string>} */
  const drawn = new WeakMap();
  function update() {
    const looks = new Map(effects().map((each) => [each.id, each.look]));
    for (const button of /** @type {NodeListOf<HTMLButtonElement>} */ (root.querySelectorAll("button"))) {
      const look = looks.get(button.value), name = button.firstChild?.textContent ?? "";
      const on = button.getAttribute("aria-pressed") === "true", drawnAs = [look?.enamel, name, on].join();
      if (!look || button.value === PEDAL || drawn.get(button) === drawnAs) continue;
      drawn.set(button, drawnAs);
      button.style.setProperty("--rows", String(rowsOf(lines(name, NARROWEST - 7).length)));
      const enamel = [1, 3, 5].map((at) => parseInt(look.enamel.slice(at, at + 2), 16));
      paint(button, stompbox(name, enamel, on, seedOf(button.value)));
    }
  }
  new MutationObserver(update).observe(root, { subtree: true, childList: true, attributeFilter: ["aria-pressed"] });
  update();
}
