/**
 * The sheet of the wall of the desk: the plate of the shelf, the boards of the shelf with its records, the plate of Up
 * next, the body of its case, and the line of an empty queue.
 * Each plate is three slices of cells: the left end, the middle laid again and again to the width it is laid at, and the
 * right end. A letter in a slice names a color of the plate, and a dot leaves the cell clear. A plate with `again` gets
 * to a height by laying the rows from `again[0]` to `again[1]` again before its last rows, or by leaving out rows just
 * before `again[1]`.
 * The boards, the records, their keys, their tag and the body of the case are the sprites of v0.7.0. A shadow follows
 * the outline of what it falls from, as the drop shadow of v0.7.0 did.
 * The titles write with the bold letters of the plates. The tag of the record on the deck writes with the letters of
 * its sprite, only those of its text in Portuguese: ask coversTag() first, and leave a text with another letter in the
 * HTML. The line of an empty queue writes with the 5x7 letters of the screens of the decks, only those its two texts
 * use: capitals 7 cells high, an x 5, and 2 more under the baseline. Its text is bold: each lit cell also lights the one
 * on its right, unless one of the next two is lit already. The á is the a with its mark on top, one cell higher, so it
 * does not touch the letter. Ask coversSmall() first, and leave a text with another letter in the HTML.
 */

import { INK, OUTLINE, SHADOW, dot, rgb } from "../engine.js";
import { BOLD, advance, covers, write } from "../letters.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @import { Face } from "../letters.js" */
/**
 * @typedef {{colors: Readonly<Record<string, number>>, rows: readonly (readonly [string, string, string])[],
 *   again?: readonly [number, number]}} Plate
 */
/** @typedef {{width: number, bits: Uint8Array<ArrayBuffer>}} Glyph */
/**
 * @typedef {{x: number, y: number, width: number, height: number, key: {x: number, y: number, digit: string} | null,
 *   tag: {y: number, text: string} | null}} Shelved
 */

/** @type {Plate} */
const SHELF = {
  colors: { a: rgb(14, 7, 3), b: rgb(255, 244, 212), c: rgb(196, 150, 104), d: rgb(226, 190, 140), e: rgb(30, 14, 8), f: rgb(58, 29, 17) },
  rows: [
    ["...aaaaaaa", "a", "aa..."],
    ["..abbbbbbb", "b", "bca.."],
    [".aabdddddd", "d", "dcaa."],
    ["abbdeeeeee", "e", "edcca"],
    ["abdeefffff", "f", "eedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeffffff", "f", "fedca"],
    ["abdeefffff", "f", "eedca"],
    ["accdeeeeee", "e", "edcca"],
    [".aacdddddd", "d", "dcaa."],
    ["..accccccc", "c", "cca.."],
    ["...aaaaaaa", "a", "aa..."],
  ],
};
const SHELF_LETTERS = rgb(246, 227, 194);
const SHELF_LETTERS_SHADOW = rgb(14, 7, 3);
const SHELF_DROP = rgb(12, 2, 0, 128);
const DROP = 2;
const BOARDS_OVER_TITLE = 3;
const KEY_SIZE = 7;
const KEY_INK = rgb(14, 7, 3);
const TAG_WIDTH = 65;
const TAG_INK = rgb(251, 239, 217);
const TAG_SHADOW = rgb(14, 7, 3);
const HANDLE_WIDTH = 68;
const HANDLE_TOP = 102;
const HANDLE_FROM_AXIS = 33.5;

/** @type {Plate} */
const CASE = {
  colors: { a: rgb(14, 7, 3), b: rgb(252, 249, 242), c: rgb(226, 211, 194), d: rgb(120, 104, 88), e: rgb(198, 178, 157), f: rgb(62, 48, 38), g: rgb(29, 14, 7) },
  rows: [
    ["...aaa", "a", "aaa...."],
    ["..abbb", "b", "bbba..."],
    [".abccc", "c", "cccba.."],
    ["abcbde", "c", "bdecba."],
    ["abcfaf", "c", "fafceag"],
    ["abcede", "c", "edeceag"],
    ["abcccc", "c", "cccceag"],
    ["abcccc", "c", "cccceag"],
    ["abcccc", "c", "cccceag"],
    ["abcccc", "c", "cccceag"],
    ["abcbde", "c", "bdeceag"],
    ["abcfaf", "c", "fafceag"],
    ["abcede", "c", "edeceag"],
    [".abccc", "c", "ccceagg"],
    ["..abee", "e", "eeeagg."],
    ["...aaa", "a", "aaagg.."],
    ["....gg", "g", "gggg..."],
  ],
};
const CASE_AXIS = 74.5;
const EMPTY_LETTERS = rgb(251, 239, 217);

/** @type {Readonly<Record<string, readonly string[]>>} */
const SMALL = {
  A: [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"], T: ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
  a: [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"], e: [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
  f: ["..##", ".#..", "###.", ".#..", ".#..", ".#..", ".#.."], h: ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
  i: [".#.", "...", "##.", ".#.", ".#.", ".#.", "###"], l: ["##.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
  m: [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"], p: [".....", ".....", "####.", "#...#", "#...#", "#...#", "####.", "#....", "#...."],
  q: [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", "....#"], s: ["....", "....", ".###", "#...", ".##.", "...#", "###."],
  t: [".#..", ".#..", "###.", ".#..", ".#..", ".#..", "..##"], u: [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"],
  v: [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."], y: [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
  z: [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"], " ": ["...", "...", "...", "...", "...", "...", "..."],
  ".": [".", ".", ".", ".", ".", ".", "#"],
};
/** @type {Readonly<Record<string, readonly string[]>>} */
const DIACRITICS = { "́": ["..#", ".#."] };
/** @type {Readonly<Record<string, string>>} */
const ACCENTED = { "á": "á" };

/**
 * @template T
 * @param {Readonly<Record<string, T>>} table
 * @param {string} key
 * @returns {T | undefined}
 */
const own = (table, key) => (Object.hasOwn(table, key) ? table[key] : undefined);

/**
 * The row of the plate laid at a row of a height.
 * @param {Plate} plate
 * @param {number} height
 * @param {number} row
 */
function rowAt(plate, height, row) {
  const { length } = plate.rows;
  const [from, to] = plate.again ?? [0, length];
  if (row >= height - (length - to)) return row - height + length;
  return row < to ? row : from + ((row - to) % (to - from));
}

/**
 * @param {Brush} brush
 * @param {Plate} plate
 * @param {number} x
 * @param {number} y
 * @param {number} width
 * @param {number} [height]
 */
function lay(brush, plate, x, y, width, height = plate.rows.length) {
  for (let row = 0; row < height; row++) {
    const [left, middle, right] = plate.rows[rowAt(plate, height, row)];
    const inside = Math.max(0, width - left.length - right.length);
    const cells = left + middle.repeat(Math.ceil(inside / middle.length)).slice(0, inside) + right;
    [...cells].forEach((cell, column) => {
      if (cell !== ".") dot(brush, x + column, y + row, plate.colors[cell]);
    });
  }
}

/**
 * Draws on a clear brush, then lays each cell it drew `by` cells to the right and down in the color of the shadow,
 * and what it drew over that.
 * @param {Brush} brush
 * @param {number} color
 * @param {number} by
 * @param {Sheet} draw
 */
function dropped(brush, color, by, draw) {
  const lifted = { cells: new Uint32Array(brush.cells.length), width: brush.width, height: brush.height };
  draw(lifted);
  for (const shift of [by, 0]) {
    lifted.cells.forEach((cell, at) => {
      if (cell >>> 24) dot(brush, (at % brush.width) + shift, Math.floor(at / brush.width) + shift, shift ? color : cell);
    });
  }
}

/**
 * @param {string} letter
 * @returns {Glyph | undefined}
 */
function small(letter) {
  const accented = own(ACCENTED, letter) ?? "";
  const rows = own(SMALL, accented[0] ?? letter);
  if (!rows) return undefined;
  const mark = own(DIACRITICS, accented[1] ?? "");
  const width = rows[0].length + 1;
  const bits = new Uint8Array(width * rows.length);
  rows.forEach((row, j) => {
    [...row].forEach((bit, i) => {
      if (bit !== "#") return;
      bits[j * width + i] = 1;
      if (row[i + 1] !== "#" && row[i + 2] !== "#") bits[j * width + i + 1] = 1;
    });
  });
  if (mark) {
    const left = Math.floor((rows[0].length - mark[0].length) / 2);
    mark.forEach((row, j) => {
      [...row].forEach((bit, i) => {
        if (bit === "#") bits[j * width + left + i] = 1;
      });
    });
  }
  return { width, bits };
}

/** @param {string} text */
export const coversSmall = (text) => [...text].every((letter) => small(letter) !== undefined);

/** @param {string} text */
const smallAdvance = (text) => [...text].reduce((cells, letter) => cells + /** @type {Glyph} */ (small(letter)).width + 1, 0);

/**
 * @param {Brush} brush
 * @param {string} text
 * @param {number} x
 * @param {number} baseline
 * @param {number} color
 */
function writeSmall(brush, text, x, baseline, color) {
  let pen = x;
  for (const letter of text) {
    const { width, bits } = /** @type {Glyph} */ (small(letter));
    const raised = own(ACCENTED, letter) ? 1 : 0;
    bits.forEach((bit, at) => {
      const row = Math.floor(at / width);
      if (bit) dot(brush, pen + (at % width), baseline - 7 + row - (row < 2 ? raised : 0), color);
    });
    pen += width + 1;
  }
}

/** @param {string} text */
export const coversTag = (text) => covers(text.toUpperCase(), TAG_FACE);

/**
 * The plate of the shelf with its title, and the shadow of the plate one cell to the right and one down.
 * @param {string} title
 * @returns {Sheet}
 */
export const shelfPlate = (title) => (brush) => {
  dropped(brush, SHELF_DROP, 1, (lifted) => lay(lifted, SHELF, 0, 0, brush.width - 1));
  write(brush, title, BOLD, 10, 15, SHELF_LETTERS_SHADOW);
  write(brush, title, BOLD, 10, 14, SHELF_LETTERS);
};

/**
 * The boards of the shelf from a few cells over the row of its title down, and each record on them with its key and,
 * on the deck, its tag in place of the line that says so.
 * @param {number} title
 * @param {readonly Shelved[]} records
 * @returns {Sheet}
 */
export const shelfBoards = (title, records) => (brush) => {
  const top = title - BOARDS_OVER_TITLE, width = brush.width - DROP;
  const back = brush.height - DROP - top - TOP_BOARD.rows.length - BOTTOM_BOARD.rows.length;
  dropped(brush, SHADOW, DROP, (lifted) => {
    lay(lifted, TOP_BOARD, 0, top, width);
    lay(lifted, BACK_BOARDS, 0, top + TOP_BOARD.rows.length, width, back);
    lay(lifted, BOTTOM_BOARD, 0, top + TOP_BOARD.rows.length + back, width);
  });
  dropped(brush, SHELF_DROP, DROP, (lifted) => {
    for (const { x, y, width, height, key, tag } of records) {
      lay(lifted, RECORD, x, y, width, height);
      if (key) {
        lay(lifted, KEY, key.x, key.y, KEY_SIZE);
        write(lifted, key.digit, DIGIT_FACE, key.x + 2, key.y + 6, KEY_INK);
      }
      if (tag) {
        const text = tag.text.toUpperCase();
        lay(lifted, TAG, x + 1, tag.y, TAG_WIDTH);
        write(lifted, text, TAG_FACE, x + 21, tag.y + 7, TAG_SHADOW);
        write(lifted, text, TAG_FACE, x + 21, tag.y + 6, TAG_INK);
      }
    }
  });
};

/**
 * The plate of Up next, with its title centered between its screws.
 * @param {string} title
 * @returns {Sheet}
 */
export const casePlate = (title) => (brush) => {
  lay(brush, CASE, 0, 0, brush.width);
  write(brush, title, BOLD, Math.round(CASE_AXIS - (advance(title, BOLD) - 1) / 2), 12, INK);
};

/**
 * The body of the case of Up next, its back taller by stitches to the height, and its handle under its axis.
 * @type {Sheet}
 */
export const caseBody = (brush) => {
  const width = brush.width - DROP, height = brush.height - DROP;
  dropped(brush, SHADOW, DROP, (lifted) => {
    lay(lifted, CASE_BODY, 0, 0, width, height);
    lay(lifted, HANDLE, width / 2 - HANDLE_FROM_AXIS, height - CASE_BODY.rows.length + HANDLE_TOP, HANDLE_WIDTH);
  });
};

/**
 * The line of an empty queue, centered under the plate of Up next, with its shadow one cell down.
 * @param {string} text
 * @returns {Sheet}
 */
export const emptyQueue = (text) => (brush) => {
  const x = Math.round(CASE_AXIS - (smallAdvance(text) - 1) / 2);
  writeSmall(brush, text, x, 9, OUTLINE);
  writeSmall(brush, text, x, 8, EMPTY_LETTERS);
};

/** @type {Plate} */
const TOP_BOARD = {
  colors: { a: rgb(14, 7, 3), b: rgb(248, 190, 140), c: rgb(206, 116, 68), d: rgb(184, 94, 52), e: rgb(134, 64, 33), f: rgb(166, 82, 44), g: rgb(150, 70, 38), h: rgb(120, 52, 26), i: rgb(142, 67, 35), j: rgb(234, 146, 92) },
  rows: [
    ["...aaa", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "aaa..."],
    ["..abbb", "bbbbbjjjbbbbbbbbbbbbbbbbbjjbbbbbbbbbbbbbbbjjjjjbbbbbbbbbbbbbbbbbbbbjjbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbjjbbbbbbbbbbbbbbbbbbbbbbbbbbbbbjjjjbbbbbbbbbbbbbbjjjjbbbbbbbbbbbbbbjjjbbbbbbbbbbbbbbbbbbbbbbbjjjbbbbbbbbbbbbbbbbbjjbbbbbbbbbbbbbbbbbbbjjjjjbbbbbbbbbbbbbbbbbjjjjjbbbbbbbbbbbbbbbbbbbjjjbbbbbbbbbbbbbbbbbbbbbbjjbbbbbbbbbbbbbbbbbbbbbbbbjjjjbbbbbb", "bbba.."],
    [".abccc", "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc", "cccea."],
    ["abdeee", "eeeeeegggeeegffffffffffffffffffffgggggggggggggggggggggggggggfgggggggggggggggggggffggggggggggggggggfggggggggggggggggggggggggggggggggggggggggggggeeeeeeeeeeeggggggggggggggggggfggggggggggggggggggfgggfffffffffffffffffffffffffffffffffffffffffffffffffffffggggggggggggggggggggggfgggggggggggggggcccccccccccgggcccccccccccfggcccccccccccccccggggeeeeeee", "ffffea"],
    ["acdfgg", "ggehhhhhhhhheggehhhhhhhheggehhhhhhhheeeeeeeeeeeeeeeeggggeeggggggggggggggggffggggggggggggggggggffffffffffffehhhhhhhheffehhhhhhhhhhhhhefffffffffffffffffffffffgeeeeeeegffgeeeeeeeeeeeeeeeeeeeeegggeeeeegggfffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffgeeeeeeeeeeegfgeeeeeeeeeeegfgeeeeeeeeeeeeeeegffffffffgg", "ffffha"],
    ["acdhhh", "hhhhhhhhegehhhhhhhheggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggffffgeeeeeeeeeeeegfgeeeeeegggeeeeeeeggggeeeeeegfffffffffffddddeeeeeeeeeeeeeeeegffffffffffffffffffffffffffffffffffffffffffffffgggggggggggggggggfffffffffffffffffffffffffffffgggggggggggggggggggggccccccccccccccccgggccccccccccccggggfccccccccccehhhhegehhhh", "ffffha"],
    ["acdccc", "ccgggcccccccggggcccccccccccccccffffccccccccffffffffffffffffgggggggggggggggggfgggggggggggggggggggggggfffffffffffffffffffffffffffffffffffffffffffffffdhhhhddggggeeeeeeeeeeeeeeeeeeeggggeeeeeeegggggggggggggggggggggggggffffffffffffffffffffgggggggggggggggggggggggggggffffffffffffffffffffggeeeeeeeeeeeeeeeegggeeeeeeeeeeeegggggeeeeeeeeeeeeeegfgccccc", "ffffha"],
    ["acdeee", "eegggeeeeeeeggggeeeeeeeeeeeeeeeggggeeeeeeeegggggggggggggggffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffdddfffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffggggggggggggggggggggggggggggggggggehhhhhhhhhhhefffffffffffffffffffffffffffffffffffgggggggggeeeee", "ffffha"],
    ["acdegg", "gggggggggggfgggggggggggggggffggggggggggggggggggggggggffggggggggggggggggffggffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffehhhhhhhhhegghhgggffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffgggggggeeeeeeeeeeeegg", "ffffha"],
    ["acdiii", "geeeeeeeegggeeeeeeeeeeeeeeeegggeeeeeeeeggggggggggehhhhhhhhegehhhhhhhhhhhhhheggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggehhhhhhhhegggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggiiiiiiiiiiiiiii", "ggggha"],
    ["acdggg", "gggggggggggggiigggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggeeeeeeeeeeeeeeeeeeeeeegggeeeggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggiggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg", "ggggha"],
    ["acdhhh", "hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh", "hhhhha"],
    ["aaaaaa", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "aaaaaa"],
  ],
};

/** @type {Plate} */
const BACK_BOARDS = {
  colors: { a: rgb(14, 7, 3), b: rgb(78, 35, 17), c: rgb(46, 20, 9), d: rgb(52, 22, 10), e: rgb(206, 116, 68), f: rgb(120, 52, 26), g: rgb(248, 190, 140), h: rgb(134, 64, 33), i: rgb(74, 32, 14), j: rgb(150, 70, 38), k: rgb(142, 67, 35), l: rgb(100, 43, 19), m: rgb(112, 49, 21), n: rgb(56, 24, 10), o: rgb(126, 56, 25), p: rgb(166, 82, 44), q: rgb(234, 146, 92), r: rgb(184, 94, 52), s: rgb(86, 37, 16), t: rgb(138, 62, 28) },
  again: [58, 83],
  rows: [
    ["abbbbbbbbbcddddddd", "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd", "dddcbbbbbbbbba"],
    ["aeffffffffcddddddd", "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd", "dddceffffffffa"],
    ["aghhhhhhhhcddiiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iddcghhhhhhhha"],
    ["agehjjjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooossssoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmm", "lddcgehjjjjkfa"],
    ["agehjkjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooosotoossoooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lddcgehjjjjkfa"],
    ["agehjkjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmoooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooosssooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjjjkfa"],
    ["agehjkjkkfcddillll", "llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lldcgefjkjjkfa"],
    ["agehjkjkkfcddinnnn", "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn", "lldcgefjjjjkfa"],
    ["agehjkjkkfcddilooo", "oooooooooooooommmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooo", "lldcgefjjjjkfa"],
    ["agehjhjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllmmmmmmmmmmmmmmmmmmllllllllllllllllllllmmmmm", "lldcgefjjjjjfa"],
    ["agehjhjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmommmmmmmmmmmoommmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgefjjjjjfa"],
    ["agehjhjkkfcddilmmm", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllmmlllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgefjjjjjfa"],
    ["agefjhjkkfcddilooo", "oooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooo", "lldcgefjjjjkfa"],
    ["agefjkjkkfcddilooo", "ooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooomlllllllllllmoooooooooooooooooooooooommmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllmlllllllllllllllllmmmllllllllllllmmmmmmmmmmmmmmmmmmmmmmoooooooooooomllllmllllllllllllllllllllllmomlllllllmooooooo", "lldcgefjjjjkfa"],
    ["agefjjjkkfcddillll", "llllmlllllllllllllllllmmmllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooomllllllllllllllllllllllmmmmmmmmmmmmmmmmlmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllmmmmmmmmmmmmmmmmommmmmmmmmmmmmmmmmmmommmmoooooommmlll", "lldcgefjjjjkfa"],
    ["agehjjjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooommmmmmmmmmmmmmmooommmmmmmmmmmmooommmmmmmmmmmmmmmmmmmmmmlmlllllllllllmmlllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooommmmmmmmmmmmmmmm", "lldcgefjjjpkfa"],
    ["agehjjjkkfcddillll", "llmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmlllllllllllllllllmmoooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllmlllllllllllllllllllllllmmmlllllllllll", "lldcgehjjjpkfa"],
    ["agefjjjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjjpkfa"],
    ["agefjhjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllmmmlllllllllllllllllllllllllmmmllllllllllllllllmmmmm", "lldcgehjjjpkfa"],
    ["agefjfjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjjpkfa"],
    ["agefjhjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllmmmmmmmmmmmmm", "lldcgehjjjpkfa"],
    ["agefjjjkkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooommmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooommmooooooooooooooooooommmmmmmlllmmmmmmmmmmmmmmllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlmmmmmmmmmlmmmmmmmmmmmmmmmmmmmmmm", "lldcgehpjjjkfa"],
    ["agefjjjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmoooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehphjjkfa"],
    ["agehjjjjkfcddillll", "llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lldcgehpfpjkfa"],
    ["agehjjjjkfcddinnnn", "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn", "lldcgqhphpjkfa"],
    ["agehpjjjkfcddilooo", "ooooooooooooooooooooommmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooommmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmoooooooooooooommmmmmmooooooooooooooooooooommmmmmmooooooooooooooooooooooooooooooooooommmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", "lldcgqhpjpjkfa"],
    ["agehpjjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllmmlllllllllmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgqkpjpjkfa"],
    ["agehpjjjhfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooomoooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllmlllllllllllllmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgqkpjpjkfa"],
    ["agehpjjjhfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooommmoooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllmmm", "lldcgqkpjpjkfa"],
    ["agehpjjjhfcddillll", "llllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllsssslllllllllllllllll", "lldcgqkpjpjkfa"],
    ["agehjjjjhfcddillll", "lllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllssssssssssssssssssssslllsssssslllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllmmmmlmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllsotoosslllllllllllllll", "lldcgqhpjpjkfa"],
    ["agehjjjjhfcdddllll", "lllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllssslllmmmllllllllllll", "lldcgqhpjpjkfa"],
    ["agqhjjjjhfcddddmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgqhjjpjkfa"],
    ["agqhjjjjhfcdddddll", "llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lldcgqkjjpjkfa"],
    ["agqhjjjjhfcddddddn", "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn", "lldcgqkjjpjkfa"],
    ["agqhjjjjhfcddddddo", "ooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmoooooooooooooommmmmmmoooooooooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmooooooooooooooooooooommmmmmmooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooooooo", "lldcgekjppjkfa"],
    ["agqhjjjjhfcddddddl", "llllmlllllllllllllmooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooootttttttttttttttttmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooooooooooooooooomllllllllllllll", "lldcgqkjppjkfa"],
    ["agqhkjjjhfcddddddo", "oooooooooooooooooommmmlllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooootttttttttttoommooooooooooomooooooooooooooooooooooommmoooooooooooooooooooooooooommmmmmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooo", "lldcgqkjppjkfa"],
    ["agqhkjjjkfcddddddo", "oooooooooommmmmmmmmmmmmmmmmooooooommmmmmmmmmmmmmmmmmllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmttttttttttttttttttttttttttttoootttttttttttttoootttttttooooomoooooooooooooooooommoooooooooooooooommmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooo", "lldcgqkjjjjkfa"],
    ["agqhkjjjkfcddddddo", "ommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllmmmlllllllllmooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooo", "lldcgqhjjpjkfa"],
    ["agehkjjjhfcddddddm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooommoooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooommmmmmmmmmooooooooooooommmmmmmmmmmmmm", "lldcgqhjjpjkfa"],
    ["agehkjjjhfcddddddm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooommmmmmmmmmmllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgqkjjpjkfa"],
    ["agehkjjjhfcddddddm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooomllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgqkjjpjkfa"],
    ["agrhjjjjhfcddddddl", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllll", "lldcgqkjjpjjfa"],
    ["agrhjjjjhfcddddddm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooomooooooooooooooooooooomoommmmmmmmmmooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmm", "lldcgekjjpjjfa"],
    ["agrhjjjjhfcddddddm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgekjjpjjfa"],
    ["agrhkjjjhfcddddddl", "llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lldcgekjhpjjfa"],
    ["agrhkjjjhfcddddddn", "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn", "lldcgekjfpjkfa"],
    ["agrhkjjjkfcddddddo", "mmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooommmmmmmoooooooooooooommmmmmmmmmmmmmooooooommmmmmmoooo", "lldcgekjhpkkfa"],
    ["agrhkjjjkfcddddddm", "mmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllmmmmmmmmmmmlllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllmmllllmmmmmmooooooooooooooomllllllllllllllllllllmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgekjjpkkfa"],
    ["agrhkjjjhfcddddddl", "llllllllllllllllllllllllllmmmmmmmmmmlllllllllllllllllllllmmmlllllllllllllllmmmmmmmmmmmmmmmmmmmmmmssssmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmommmmmmmmmmmmmmmmooootttoolllllllmmmmmmmmmmmmmmmmmmmmlllllllllllll", "lldcgehjjpjkfa"],
    ["agrhkhjjhfcddddddl", "lllllllllllllllllllllllssssssssssssllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllmmmmmmmmmmsotoossmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllll", "lldcgehjjpjkfa"],
    ["agehkfjjhfcdddddds", "ssllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmsssmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllmmllllllllllllmmmllllllllsssssssssssssssslllsssssssssssllssssss", "lldcgehjjpjkfa"],
    ["agehkhjjhfcdddddmm", "mmlllllllllllllllllllllssssssssssssssssssssssssssslmmllllllllllllmmmlllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjpjkfa"],
    ["agrhkjjjkfcddddmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmoooooooooooomoooooooooommoooooooooommmmmmmmmmmmmllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjjjkfa"],
    ["agrhkkjjkfcdddllll", "llmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmlllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllmmmmmmmmmmmmmmmmmmmmmmllllllllmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllmmmmmmmmmmmmmmmlllllllllllllllllmmmllllllllllllllllllllll", "lldcgehjjjjkfa"],
    ["agrhkkjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjjkkfa"],
    ["agrhkjjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooomooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllmmmmmmmmmmmmmmm", "lldcgehjjjkkfa"],
    ["agrhkjkjkfcddillll", "llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lldcgehjjjkkfa"],
    ["agrhjjkjkfcddinnnn", "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn", "lldcgehjjjkkfa"],
    ["agrhjjkjkfcddilmmm", "oooooooooooooommmmmmmoooooooooooooooooooooooooooommmmmmmoooooooooooooommmmmmmooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmoooooooooooooommmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmoooooooooooooommmmmmmooooooommmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooommmm", "lldcgehjjjkkfa"],
    ["agrhjjkjkfcddilooo", "ooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooommmmmmmmmmmmmmmoooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllmllllllmmmmmooooooooooooooooooooooooooooooooooooooo", "lldcgehjjjkkfa"],
    ["agrhjjjjkfcddilooo", "oooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooo", "lldcgehjjjkkfa"],
    ["agrhjjjjkfcddilooo", "ooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooo", "lldcgehjjjkkfa"],
    ["agrhjjjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllsssssssssssssssslllsssssssssssssssllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllmmmllllmmmmmmmmmmmllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjjkkfa"],
    ["agrhjjjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllssssslllllllllllllllllllllllllllllllllllllllllllllllsllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgehjjjkkfa"],
    ["agrhjjjjkfcddillll", "lllllmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllmmmlllllmmmmmmmmmmmllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllsssssssssssssslssssssssssssssslssssssssssssllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlll", "lldcgehjjjkkfa"],
    ["agrhjjjjkfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllmlllllllllmmmlmmmoooooooooooooooooooottoooooooooooooooooooooooooooommooooooottttttommmmmmmmmlllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmm", "lldcgehjjjkkfa"],
    ["agrhjjkkkfcddilmmm", "mmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmllllllmmmmmmoooooooooooooooooomlllllllllllllmtttttttttttttttttoooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgefjjkkkfa"],
    ["agrhjjkkhfcddillll", "llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lldcgefjjkkhfa"],
    ["agehjjkjhfcddinnnn", "nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn", "lldcgefjjjkhfa"],
    ["agehjjkjhfcddilooo", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooommmmmmmoooooooooooooooooooooooooooooooooooooooooommmmmmmooooooommmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmoooooooooooooommmmmmmoooo", "lldcgefjjjkhfa"],
    ["agrhjjkjhfcddilmmm", "mmmmmlllllllllllllllllllllllsssssllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmllllllmmmllllllmmmmmmmmmmmmmm", "lldcgefjjjjkfa"],
    ["agrhjjkjhfcddillll", "lllllllllssssssssssssssssssssssssssslllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmooooooooooooooooooooooooooooooooooooooooooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllll", "lldcgefjjjjkfa"],
    ["agehjjkjhfcddillll", "llllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmlllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmooooooommmmllllllllllllllllllllllllllmmmmmmmmmmllllllllllllllllllll", "lldcgefjjkjkfa"],
    ["agehjjkjhfcddillll", "lllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllll", "lldcgefjjjjkfa"],
    ["agehjjkjhfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmoooooooooooooooooooooooooooommmoooooooooooooooooommmmmllmmmmmmmmmllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllmmmmmmmmlllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllmmllllllllsssslsssllllllllllllllllllllllllmmmm", "lldcgehjjjjkfa"],
    ["agehjjjjhfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllssssssssssssssssssssslllllllllllllsllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmm", "lldcgefjjjjkfa"],
    ["agehjjjjhfcddilmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmttttttttttttttttttttttttttttoottooooooooooooooommmoooooooooommmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllsssssssssssssslllllllllllmmmlllllllllllllmmmmmmmmmmmmmlllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgefpjjjkfa"],
    ["agehjjjjhfcddillll", "llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllsssssssssssssssssssllllllllllllllllsssnnnnnnnnnnnnnnsnnnnnnnsssssssssssssssssssssssssssssllllllllllllllllllllllllllllllllllllllllllll", "lldcgefpjjjkfa"],
    ["agehjkjjhfcddillll", "lllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllssssssssssssssssssssssssssssssslllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lldcgefpjjjkfa"],
    ["agehjkjjhfcddilmmm", "mmmmmmllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmooooooooooomoooooooooooooommmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllmlsssssssssssssssssssssssllsssssssssssssssssssllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmm", "lldcgefpjjjkfa"],
    ["agehjkjjhfcddiimmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmlllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "lldcgefpkjjkfa"],
    ["agehjkjjhfcddiiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iidcgefjkjkkfa"],
    ["agehjkjjhfcccccccc", "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc", "ccccgefjkjkkfa"],
    ["ahhhhhhhhhceeeeeee", "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeerrreeeeeeeeeeeeeeeeeeeeeeeeeeeerrrrrrrrrrrrreeeeeeeeeeeeeeeeqqqqqqqqqqqeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee", "eeechhhhhhhhha"],
    ["acccccccccceeeeeee", "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeqqqqqqeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeerrreeeeeeeeeeeerrrrrreeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeqqqeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeqqqqqqqqqqqqqeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeerrrreeeeeeeqqqqqqeeeeeeeeeeeeeeeeeeeeerrrrrreeeeeeee", "eeecccccccccca"],
    ["agqqqqqqqqqqqqqqqe", "eeeeeeeeeeeeqqqqqqeeeqqqqqqqqqqqqqqqqqqqqeeeeeeqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqggggggqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqeeeeqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqeeeeeeeqqqqqqqqqqqqqqqqqqqeqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqe", "qqqqqqqqqqqqea"],
    ["aggggggggggggggggq", "qqgggggggggggggggggggggqqqqgggggggggggggggggggggggggggggqqqggggggggggggggggggggqqgggggggggggggqqqqqgggggggggggggggggggggggggqqqqqggggggggggggggggggggggggggqqggggggggggggqqqqggggggggggggggqqqqqggggggggggggggggggggggggggggggqqggggggggggggggggggggggggqqqgggggggggggggggggqqqggggggggggggggggggqqqqqggggggggggggggggggggqqqqgggggggggggggggggggggq", "ggggggggggggqa"],
  ],
};

/** @type {Plate} */
const BOTTOM_BOARD = {
  colors: { a: rgb(14, 7, 3), b: rgb(57, 24, 16), c: rgb(206, 116, 68), d: rgb(184, 94, 52), e: rgb(150, 70, 38), f: rgb(142, 67, 35), g: rgb(120, 52, 26), h: rgb(166, 82, 44), i: rgb(134, 64, 33), j: rgb(234, 146, 92), k: rgb(0, 0, 0, 102) },
  rows: [
    ["abbbbb", "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb", "bbbbba"],
    ["accccc", "cccccccccdddccccdddddcccccccccccccccccccccddddccccccccccddddcccccccccccccccdddddcccccccccccccdddccccccccccccccccccddccccccccccccccccccccccccccccccddccccccccccccccccccccccccdddddccccccccccddccccccccccccccccdddddccccccccccccccccdddddcccccccccccccccccccccccccccccddcccccccccccccccdddddcccccccccccccccccdddccccccccccccccccccccccccddcccccccccccc", "jjjjja"],
    ["acdeee", "eeeeeeeeeeeeheeeeeeeeeeeeeeeehhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhffffffffffffffffffffffhddhfhffffffffffffffffffffhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhddddddddddddddhhhdddddddddddigggidigggihghhhhhhhhhhhhhhhhhhhhhhhhhheeeeeeeeeeheeeeee", "hhhhga"],
    ["acdeee", "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeiggggieehhhhhhdddddddddddddddddddddhhhhhhhhhheeeeeeeeeeeeeeeeeeeeffffffffffffffffffffffffefffffffeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeehhhhhhhhhhhhhhhhheeeeeeeeeeeeeeeeeeeeehhhheeeeeeeeeeeeeeeeeeeeeeeffhdddddheffffffffffffffffffffeeeeeeeeeeeeeeeeeeee", "eeeega"],
    ["acdfff", "ffffffeeeefffffffffffffeeffffffffffiggggggiddddddddddddheeeeeeeeeeeeeeeeeeeeeeeeehhhhhhhhhhhhhhhhhhhhhhehhhhhhhhhhhhhhhheeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeehhhhhhhhhhhhhhhhhhhhhhhheehhhhhhhhhhhhhheeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeehgggghheeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeffffffff", "eeeega"],
    ["acdfee", "eeeeeeeeeeeeeehhhhhhhhhhhhhhigggggihhhhhhhhhhhhhhhhhhehhhhhddddddddddddddddhehdddddddddddddddhehdddddddddddheeeeeeeeeeeeeehhhhhhhhhhiggieiggieeeeeeeeeeeeeehddddddddhehdddddddddheehddddddheedeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeehhheefhhhhhhhhhhhhhhhhhhhhhhhhhhhhfhhhhhhhhhhhhhhhhhfhhhhhhhfffffffffffffffee", "eeeega"],
    ["acdeee", "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeehhhhhhhhheeeeeeeeeeeefffffffffffeffffffffffffeeffffffffffffffffffhhhhhhhhhhhhhfhhhhhhhhhhehhhhhhhhhhhhhhhhhhhheehhhhhhhhhhhhhhhhhhhhhhhhhhhhehhhhheeeee", "eeeeia"],
    [".acfff", "fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffiggggiffiggifffffffffffiiiiiihhhhhhhhhhhiiiiifffiifffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff", "fffiak"],
    ["..aggg", "gggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg", "gggakk"],
    ["...aaa", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "aaakkk"],
  ],
};

/** @type {Plate} */
const RECORD = {
  colors: { a: rgb(14, 7, 3), b: rgb(96, 64, 46), c: rgb(42, 26, 18) },
  again: [2, 3],
  rows: [
    ["..", "a", ".."],
    [".a", "b", "a."],
    ["ab", "c", "ca"],
    [".a", "c", "a."],
    ["..", "a", ".."],
  ],
};

/** @type {Plate} */
const TAG = {
  colors: { a: rgb(14, 7, 3), b: rgb(96, 64, 46), c: rgb(42, 26, 18), d: rgb(255, 220, 150), e: rgb(232, 140, 40), f: rgb(170, 80, 20) },
  rows: [
    ["..", "a", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.."],
    [".a", "c", "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccca."],
    ["ab", "c", "ccccccccccccaaccccccccccccccccccccccccccccccccccccccccccccccca"],
    ["ab", "c", "cccccccccccadeacccccccccccccccccccccccccccccccccccccccccccccca"],
    ["ab", "c", "cccccccccccaefacccccccccccccccccccccccccccccccccccccccccccccca"],
    ["ab", "c", "ccccccccccccaaccccccccccccccccccccccccccccccccccccccccccccccca"],
    ["ab", "c", "ccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccca"],
    ["aa", "a", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"],
  ],
};

/** @type {Face} */
const TAG_FACE = { N: ["#..#", "##.#", "#.##", "#..#"], O: ["###", "#.#", "#.#", "###"], " ": [".", ".", ".", "."], P: ["##.", "#.#", "##.", "#.."], R: ["##.", "#.#", "##.", "#.#"], A: [".#.", "#.#", "###", "#.#"], T: ["###", ".#.", ".#.", ".#."] };

/** @type {Plate} */
const KEY = {
  colors: { a: rgb(250, 238, 210), b: rgb(238, 220, 180), c: rgb(196, 150, 104) },
  rows: [
    [".aa", "a", "aa."],
    ["abb", "b", "bbc"],
    ["abb", "b", "bbc"],
    ["abb", "b", "bbc"],
    ["abb", "b", "bbc"],
    ["abb", "b", "bbc"],
    [".cc", "c", "cc."],
  ],
};

/** @type {Face} */
const DIGIT_FACE = { "1": [".#.", "##.", ".#.", ".#.", "###"], "2": ["###", "..#", "###", "#..", "###"], "3": ["###", "..#", "###", "..#", "###"], "4": ["#.#", "#.#", "###", "..#", "..#"], "5": ["###", "#..", "###", "..#", "###"], "6": ["###", "#..", "###", "#.#", "###"], "7": ["###", "..#", "..#", ".#.", ".#."], "8": ["###", "#.#", "###", "#.#", "###"], "9": ["###", "#.#", "###", "..#", "###"] };

/** @type {Plate} */
const CASE_BODY = {
  colors: { a: rgb(14, 7, 3), b: rgb(255, 246, 214), c: rgb(246, 212, 140), d: rgb(170, 108, 32), e: rgb(226, 164, 64), f: rgb(198, 136, 48), g: rgb(118, 70, 20), h: rgb(234, 146, 92), i: rgb(46, 20, 9), j: rgb(184, 94, 52), k: rgb(250, 232, 212), l: rgb(150, 70, 38), m: rgb(98, 43, 21), n: rgb(206, 116, 68), o: rgb(35, 17, 9), p: rgb(40, 19, 9), q: rgb(62, 27, 12), r: rgb(29, 14, 7), s: rgb(78, 35, 17), t: rgb(60, 30, 16), u: rgb(240, 196, 138) },
  again: [33, 38],
  rows: [
    ["..........................................................................aaaaaaa........", ".....", "........aaaaaaa.........................................................................."],
    [".........................................................................abcccccda.......", ".....", ".......abcccccda........................................................................."],
    [".........................................................................aceeeeeda.......", ".....", ".......aceeeeeda........................................................................."],
    [".........................................................................acfffffda.......", ".....", ".......acfffffda........................................................................."],
    ["........................................................................aaaaaaaaaaa......", ".....", "......aaaaaaaaaaa........................................................................"],
    [".......................................................................abccdcccdccda.....", ".....", ".....abccdcccdccda......................................................................."],
    [".......................................................................abeegeeegeeda.....", ".....", ".....abeegeeegeeda......................................................................."],
    ["bcccccccaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaadddgdddgddgaaaaaa", "aaaaa", "aaaaaadddgdddgddgaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaacccccccc"],
    ["bhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhiiiiiiiiiiihhhhhh", "hhhhh", "hhhhhhiiiiiiiiiiihhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhe"],
    ["cjjjjjjjjjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkk", "jjjkk", "kkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjkkjjjjjjjjjjje"],
    ["cllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll", "lllll", "lllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllle"],
    ["cmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm", "mmmmm", "mmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmf"],
    [".aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "aaaaa", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa."],
    [".ahnjlaoooppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppp", "ppppp", "pppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppsssahnjla."],
    [".ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla."],
    ["..ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla.."],
    ["..ahkjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnkla.."],
    ["..ahkjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnkla.."],
    ["...ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla..."],
    ["...ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla..."],
    ["...ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla..."],
    ["....ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla...."],
    ["....ahkjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnkla...."],
    ["....ahkjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnkla...."],
    [".....ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla....."],
    [".....ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla....."],
    [".....ahnjlaoooqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", "qqqqq", "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqsssahnjla....."],
    ["......ahnjlaooopppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppp", "ppppp", "ppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppqqqahnjla......"],
    ["......ahkjlaooopppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppp", "ppppp", "ppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppqqqahnkla......"],
    ["......ahkjlaooopppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppp", "ppppp", "ppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppqqqahnkla......"],
    [".......ahnjlaoooppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppp", "ppppp", "pppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppppqqqahnjla......."],
    [".......ahnjlaoooaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "aaaaa", "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaqqqahnjla......."],
    ["........ahnjlaooorsssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssss", "sssss", "sssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssrsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahnjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnjla........"],
    ["........ahkjlaoooriiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "iiiii", "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiirsssahnkla........"],
    ["........ahkjlaooorooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", "ooooo", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooorsssahnkla........"],
    [".......ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......."],
    [".......ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......."],
    [".......ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......."],
    [".......ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......."],
    [".......ahkjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla......."],
    [".......ahkjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla......."],
    ["......ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......"],
    ["......ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......"],
    ["......ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......"],
    ["......ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla......"],
    ["......ahkjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla......"],
    ["......ahkjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla......"],
    [".....ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla....."],
    [".....ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla....."],
    [".....ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla....."],
    [".....ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla....."],
    [".....ahkjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla....."],
    [".....ahkjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla....."],
    ["....ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla...."],
    ["....ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla...."],
    ["....ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla...."],
    ["....ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla...."],
    ["....ahkjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla...."],
    ["....ahkjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla...."],
    ["...ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla..."],
    ["...ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla..."],
    ["...ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla..."],
    ["...ahnjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla..."],
    ["...ahkjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla..."],
    ["...ahkjlaooortttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "ttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla..."],
    ["..ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla.."],
    ["..ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla.."],
    ["..ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla.."],
    ["..ahnjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnjla.."],
    ["..ahkjlaooorttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt", "ttttt", "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttrsssahnkla.."],
    ["..ahkjlaooorooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", "ooooo", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooorsssahnkla.."],
    [".ahnjlaoooroooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", "ooooo", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooorsssahnjla."],
    [".ahnjlaoooroooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", "ooooo", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooorsssahnjla."],
    [".ahnjlaoooroooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", "ooooo", "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooorsssahnjla."],
    [".ahnjlarrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrr", "rrrrr", "rrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrahnjla."],
    [".ahnjlaoooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo", "ooooo", "ooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooahnjla."],
    [".ahnjlaooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooaaaaaaaaaooooooo", "ooooo", "oooooooaaaaaaaaaooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooahnjla."],
    ["ahhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhibbbbbbbbbihhhhhh", "hhhhh", "hhhhhhibbbbbbbbbihhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhha"],
    ["ajjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjibcccccccccdijjjjj", "jjjjj", "jjjjjibcccccccccdijjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjja"],
    ["aaaiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiacdddddddddgaiiiii", "iiiii", "iiiiiacdddddddddgaiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiaaa"],
    ["bbbimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiddddddddgiiimmmm", "mmmmm", "mmmmmmiddddddddgiiimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiccf"],
    ["cbecimmmmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmmiiibceeeeedgiiimmuu", "mmmuu", "uummiiibceeeeedgiiimmmmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmmicdgf"],
    ["cbeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiccibceeeeedgiccimmm", "mmmmm", "mmmiccibceeeeedgiccimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmicedgf"],
    ["cceeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiedibceeeeedgiceiimm", "mmmmm", "mmmiedibceeeeedgiceiimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceedgf"],
    ["cceeeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmicedibciiiiedgicedimm", "mmmmm", "mmicedibciiiiedgicedimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceeedgf"],
    ["cceeeeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceiibcigggedgiiediim", "mmmmm", "mmiceiibcigggedgiiediimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceeeedgf"],
    ["ccebgeeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmicedibcigggedgicediim", "mmmmm", "mmicedibcigggedgicediimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceeebgdgf"],
    ["ccegpeeeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiedibcigggedgiceiiim", "mmmmm", "mmmiedibcigggedgiceiiimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceeeegpdgf"],
    ["cceeeebgeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiddibcigggedgiddiimm", "mmmmm", "mmmiddibcigggedgiddiimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceebgeeedgf"],
    ["cceeeegpeeecimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiiibcccccedgiiiiimm", "mmmmm", "mmmmiiibcccccedgiiiiimmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmiceeegpeeedgf"],
    ["ccffffffffffcimmmmmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmmmiibcepppedgiiiimuu", "mmmuu", "uummmiibcepppedgiiiimmmuummmuummmuummmuummmuummmuummmuummmuummmuummmuummmmmicffffffffffgf"],
    ["dddddddddddddissssssssssssssssssssssssssssssssssssssssssssssssssssssssssibcecpcedgiisssss", "sssss", "ssssssibcecpcedgiisssssssssssssssssssssssssssssssssssssssssssssssssssssssssiddddddddddddd"],
    [".ddddddddddddaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaabceeceedgaaaaaaa", "aaaaa", "aaaaaaabceeceedgaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaadddddddddddd."],
    ["........................................................................abceeeeedga......", ".....", "......abceeeeedga........................................................................"],
    [".........................................................................addddddda.......", ".....", ".......addddddda........................................................................."],
    ["..........................................................................aaaaaaa........", ".....", "........aaaaaaa.........................................................................."],
  ],
};

/** @type {Plate} */
const HANDLE = {
  colors: { a: rgb(14, 7, 3), b: rgb(46, 20, 9), c: rgb(255, 246, 214), d: rgb(226, 164, 64), e: rgb(170, 108, 32), f: rgb(118, 70, 20), g: rgb(198, 136, 48), h: rgb(40, 19, 9), i: rgb(98, 43, 21), j: rgb(150, 70, 38), k: rgb(206, 116, 68), l: rgb(184, 94, 52), m: rgb(234, 146, 92), n: rgb(120, 52, 26), o: rgb(78, 35, 17) },
  rows: [
    ["..aaaaaaaaaaa.....................", ".", "...................aaaaaaaaaaa..."],
    [".bcccccccccccb....................", ".", "..................bcccccccccccb.."],
    ["bcdddddddddddeb...................", ".", ".................bcdddddddddddeb."],
    ["acdcfgdddcfgdea...................", ".", ".................acdcfgdddcfgdea."],
    ["bcdfhhdddfhhdebb..................", ".", ".................bcdfhhdddfhhdebb"],
    ["bcdghgdddghgdebbi.................", ".", "...............iibcdghgdddghgdebb"],
    ["bcdddddddddddebb..................", ".", ".................bcdddddddddddebb"],
    [".bceeeeeeeeeebbb..................", ".", "..................bceeeeeeeeeebbb"],
    ["..bbbjklljbbbbb...................", ".", "...................bbbjklljbbbbb."],
    ["...bbjklljbbbb....................", ".", "....................bbjklljbbbb.."],
    ["....bjklljkbb.....................", ".", "...................bbkjklljb....."],
    ["....bjklljmmmaaaaaaaaaaaaaaaaaaaaa", "a", "aaaaaaaaaaaaaaaaaaammmjklljb....."],
    ["....bjklljmmmmmmmmmmmmmmmmmmmmmmmm", "m", "mmmmmmmmmmmmmmmmmmmmmmjklljb....."],
    ["....bjklljkkkkkkkkkkkkkkkkkkkkkkkk", "k", "kkkkkkkkkkkkkkkkkkkkkkjklljb....."],
    ["....bjklljnnnnnnnnnnnnnnnnnnnnnnnn", "n", "nnnnnnnnnnnnnnnnnnnnnnjklljb....."],
    [".....bnnnkkkkkkkkkkkkkkkkkkkkkkkkk", "k", "kkkkkkkkkkkkkkkkkkkkkkknnnb......"],
    [".......jjjjjjjjjjjjjjjjjjjjjjjjjjj", "j", "jjjjjjjjjjjjjjjjjjjjjjjjj........"],
    [".......aaooooooooooooooooooooooooo", "o", "oooooooooooooooooooooooaa........"],
    [".........aaaaaaaaaaaaaaaaaaaaaaaaa", "a", "aaaaaaaaaaaaaaaaaaaaaaa.........."],
  ],
};
