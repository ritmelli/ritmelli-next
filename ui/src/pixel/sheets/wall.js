/**
 * The sheet of the wall of the desk: the plate of the shelf, the plate of Up next, and the notice of an empty queue.
 * Each plate is three slices of cells: the left end, one middle column repeated to the width it is laid at, and the
 * right end. A letter in a slice names a color of the plate, and a dot leaves the cell clear.
 * The titles write with the bold letters of the plates. The notice writes with the 5x7 letters of the screens of the
 * decks: capitals 7 cells high, an x 5, and 2 more under the baseline. Its text is bold: each lit cell also lights the
 * one on its right, unless one of the next two is lit already. An accented letter is its base letter with the mark on
 * top, and a small accented letter has its mark one cell higher, so it does not touch the letter. Ask coversSmall()
 * first, and leave a text with another letter in the HTML.
 */

import { INK, OUTLINE, dot, rgb } from "../engine.js";
import { BOLD, advance, write } from "../letters.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @typedef {{colors: Readonly<Record<string, number>>, rows: readonly (readonly [string, string, string])[]}} Plate */
/** @typedef {{width: number, top: number, bits: Uint8Array<ArrayBuffer>}} Glyph */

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
const NOTICE_LETTERS = rgb(251, 239, 217);

/** @type {Readonly<Record<string, readonly string[]>>} */
const SMALL = {
  A: [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"], B: ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
  C: [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."], D: ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
  E: ["#####", "#....", "#....", "####.", "#....", "#....", "#####"], F: ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
  G: [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"], H: ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
  I: ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"], J: ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
  K: ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"], L: ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
  M: ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"], N: ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
  O: [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."], P: ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
  Q: [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"], R: ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
  S: [".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###."], T: ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
  U: ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."], V: ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
  W: ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"], X: ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
  Y: ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."], Z: ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
  a: [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"], b: ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
  c: ["....", "....", ".###", "#...", "#...", "#...", ".###"], d: ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
  e: [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."], f: ["..##", ".#..", "###.", ".#..", ".#..", ".#..", ".#.."],
  g: [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", ".###."], h: ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
  i: [".#.", "...", "##.", ".#.", ".#.", ".#.", "###"], j: ["..#", "...", ".##", "..#", "..#", "..#", "..#", "#.#", ".#."],
  k: ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"], l: ["##.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
  m: [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"], n: [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
  o: [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."], p: [".....", ".....", "####.", "#...#", "#...#", "#...#", "####.", "#....", "#...."],
  q: [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", "....#"], r: ["....", "....", "#.##", "##..", "#...", "#...", "#..."],
  s: ["....", "....", ".###", "#...", ".##.", "...#", "###."], t: [".#..", ".#..", "###.", ".#..", ".#..", ".#..", "..##"],
  u: [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"], v: [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
  w: [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."], x: [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
  y: [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####", "....#", ".###."], z: [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
  "0": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."], "1": [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###"],
  "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"], "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
  "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."], "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
  "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."], "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
  "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."], "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
  " ": ["...", "...", "...", "...", "...", "...", "..."], ".": [".", ".", ".", ".", ".", ".", "#"], ",": ["..", "..", "..", "..", "..", "..", ".#", ".#", "#."],
  ":": [".", ".", "#", ".", ".", "#", "."], ";": ["..", "..", ".#", "..", "..", ".#", "#."], "-": ["....", "....", "....", "####", "....", "....", "...."],
  "–": [".....", ".....", ".....", "#####", ".....", ".....", "....."], "—": ["......", "......", "......", "######", "......", "......", "......"],
  "|": ["#", "#", "#", "#", "#", "#", "#", "#", "#"], "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
  "(": ["..#", ".#.", "#..", "#..", "#..", ".#.", "..#"], ")": ["#..", ".#.", "..#", "..#", "..#", ".#.", "#.."],
  "[": ["##", "#.", "#.", "#.", "#.", "#.", "##"], "]": ["##", ".#", ".#", ".#", ".#", ".#", "##"],
  "!": ["#", "#", "#", "#", "#", ".", "#"], "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
  "'": ["#", "#", ".", ".", ".", ".", "."], "’": [".#", "#.", "..", "..", "..", "..", ".."], "\"": ["#.#", "#.#", "...", "...", "...", "...", "..."],
  "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"], "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
  "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."], "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
  "#": [".#.#.", "#####", ".#.#.", ".#.#.", "#####", ".#.#.", "....."], "%": ["##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"],
  "_": [".....", ".....", ".....", ".....", ".....", ".....", ".....", "#####"], "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
  "•": ["...", "...", ".#.", "###", ".#.", "...", "..."], "·": [".", ".", ".", "#", ".", ".", "."], "~": [".....", ".....", ".#..#", "#.##.", ".....", ".....", "....."],
  "$": [".###.", "#.#.#", "#.#..", ".###.", "..#.#", "#.#.#", ".###."], "<": ["...#", "..#.", ".#..", "#...", ".#..", "..#.", "...#"], ">": ["#...", ".#..", "..#.", "...#", "..#.", ".#..", "#..."],
  "⋯": [".....", ".....", ".....", ".....", "#.#.#", ".....", "....."],
};
/** @type {Readonly<Record<string, readonly string[]>>} */
const MARKS = { "́": ["..#", ".#."], "̀": ["#..", ".#."], "̂": [".#.", "#.#"], "̃": [".#.#", "#.#."], "̈": ["#.#"] };
/** @type {Readonly<Record<string, string>>} */
const ACCENTED = { "á": "á", "à": "à", "â": "â", "ã": "ã", "ä": "ä", "é": "é", "è": "è", "ê": "ê", "ë": "ë",
  "í": "í", "ì": "ì", "î": "î", "ï": "ï", "ó": "ó", "ò": "ò", "ô": "ô", "õ": "õ", "ö": "ö",
  "ú": "ú", "ù": "ù", "û": "û", "ü": "ü", "ñ": "ñ", "Á": "Á", "À": "À", "Â": "Â", "Ã": "Ã", "Ä": "Ä",
  "É": "É", "Ê": "Ê", "Í": "Í", "Ó": "Ó", "Ô": "Ô", "Õ": "Õ", "Ö": "Ö", "Ú": "Ú", "Ü": "Ü", "Ñ": "Ñ" };
/** @type {Readonly<Record<string, string>>} */
const CEDILLA = { "ç": "c", "Ç": "C" };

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
  const rows = own(SMALL, accented[0] ?? own(CEDILLA, letter) ?? letter);
  if (!rows) return undefined;
  const mark = own(MARKS, accented[1] ?? "");
  const capital = letter === letter.toUpperCase() && letter !== letter.toLowerCase();
  const top = mark && capital ? -2 : 0;
  const width = rows[0].length + 1;
  const bits = new Uint8Array(width * (Math.max(rows.length, own(CEDILLA, letter) ? 9 : 0) - top));
  rows.forEach((row, j) => {
    [...row].forEach((bit, i) => {
      if (bit !== "#") return;
      bits[(j - top) * width + i] = 1;
      if (row[i + 1] !== "#" && row[i + 2] !== "#") bits[(j - top) * width + i + 1] = 1;
    });
  });
  if (mark) {
    const left = Math.floor((rows[0].length - mark[0].length) / 2);
    const down = !capital && mark.length === 1 ? 1 : 0;
    if (!capital) bits.fill(0, 0, 2 * width);
    mark.forEach((row, j) => {
      [...row].forEach((bit, i) => {
        if (bit === "#") bits[(down + j) * width + left + i] = 1;
      });
    });
  }
  if (own(CEDILLA, letter)) {
    const middle = Math.floor(rows[0].length / 2);
    bits[7 * width + middle] = 1;
    bits[8 * width + middle - 1] = 1;
  }
  return { width, top, bits };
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
    const { width, top, bits } = /** @type {Glyph} */ (small(letter));
    const raised = letter !== letter.toUpperCase() && letter.normalize("NFD").length > 1 && letter !== "ç" ? 1 : 0;
    bits.forEach((bit, at) => {
      const row = Math.floor(at / width);
      if (bit) dot(brush, pen + (at % width), baseline + top - 7 + row - (row < 2 ? raised : 0), color);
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
 * The notice of an empty queue, centered under the plate of Up next, with its shadow one cell down.
 * @param {string} text
 * @returns {Sheet}
 */
export const emptyNotice = (text) => (brush) => {
  const x = Math.round(CASE_AXIS - (smallAdvance(text) - 1) / 2);
  writeSmall(brush, text, x, 9, OUTLINE);
  writeSmall(brush, text, x, 8, NOTICE_LETTERS);
};
