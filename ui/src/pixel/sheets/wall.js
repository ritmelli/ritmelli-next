/**
 * The sheet of the wall of the desk: the plate of the shelf, the plate of Up next, and the line of an empty queue.
 * Each plate is three slices of cells: the left end, one middle column repeated to the width it is laid at, and the
 * right end. A letter in a slice names a color of the plate, and a dot leaves the cell clear.
 * The titles write with the bold letters of the plates. The line of an empty queue writes with the 5x7 letters of the
 * screens of the decks, only those its two texts use: capitals 7 cells high, an x 5, and 2 more under the baseline. Its
 * text is bold: each lit cell also lights the one on its right, unless one of the next two is lit already. The á is
 * the a with its mark on top, one cell higher, so it does not touch the letter. Ask coversSmall() first, and leave a
 * text with another letter in the HTML.
 */

import { INK, OUTLINE, dot, rgb } from "../engine.js";
import { BOLD, advance, write } from "../letters.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @typedef {{colors: Readonly<Record<string, number>>, rows: readonly (readonly [string, string, string])[]}} Plate */
/** @typedef {{width: number, bits: Uint8Array<ArrayBuffer>}} Glyph */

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
 * @param {Brush} brush
 * @param {Plate} plate
 * @param {number} width
 * @param {number} shift
 * @param {number} [shade]
 */
function lay(brush, plate, width, shift, shade) {
  plate.rows.forEach(([left, middle, right], row) => {
    const cells = left + middle.repeat(Math.max(0, width - left.length - right.length)) + right;
    [...cells].forEach((cell, column) => {
      if (cell !== ".") dot(brush, column + shift, row + shift, shade ?? plate.colors[cell]);
    });
  });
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

/**
 * The plate of the shelf with its title, and the shadow of the plate one cell to the right and one down.
 * @param {string} title
 * @returns {Sheet}
 */
export const shelfPlate = (title) => (brush) => {
  lay(brush, SHELF, brush.width - 1, 1, SHELF_DROP);
  lay(brush, SHELF, brush.width - 1, 0);
  write(brush, title, BOLD, 10, 15, SHELF_LETTERS_SHADOW);
  write(brush, title, BOLD, 10, 14, SHELF_LETTERS);
};

/**
 * The plate of Up next, with its title centered between its screws.
 * @param {string} title
 * @returns {Sheet}
 */
export const casePlate = (title) => (brush) => {
  lay(brush, CASE, brush.width, 0);
  write(brush, title, BOLD, Math.round(CASE_AXIS - (advance(title, BOLD) - 1) / 2), 12, INK);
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
