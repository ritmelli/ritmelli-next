/**
 * The bitmap letters of the plates of the desk, one cell for each pixel of a letter.
 * BOLD writes the titles: capitals 9 cells high, an x 7, and g and p 2 more under the baseline.
 * REGULAR writes the counts: digits 7 cells high, an x 5.
 * A face has only some letters. Ask covers() first, and leave a text with another letter in the HTML: write() leaves a
 * blank where a letter is missing.
 * write() puts the letters from the column x, sitting on the row above the baseline, and gives back the column where
 * the next letter goes. advance() is how far that is.
 */

import { dot } from "./engine.js";

/** @import { Brush } from "./engine.js" */
/** @typedef {Readonly<Record<string, readonly string[]>>} Face */

const BLANK = ["..."];
/** @type {Readonly<Record<string, number>>} */
const BELOW = { g: 2, p: 2 };

/** @type {Face} */
export const BOLD = {
  A: ["..###..", ".##.##.", "##...##", "##...##", "##...##", "#######", "##...##", "##...##", "##...##"],
  s: [".#####", "##....", "##....", ".####.", "....##", "....##", "#####."],
  e: [".####.", "##..##", "##..##", "######", "##....", "##....", ".#####"],
  g: [".#####", "##..##", "##..##", "##..##", "##..##", ".#####", "....##", "....##", "#####."],
  u: ["##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".#####"],
  i: ["##", "..", "##", "##", "##", "##", "##", "##", "##"],
  r: ["##.###", "######", "###...", "##....", "##....", "##....", "##...."],
  P: ["######.", "#######", "##...##", "##...##", "#######", "######.", "##.....", "##.....", "##....."],
  a: [".####.", "....##", ".#####", "##..##", "##..##", "##..##", ".#####"],
  t: [".##..", "#####", ".##..", ".##..", ".##..", ".##..", ".##..", "..###"],
  l: ["##.", "##.", "##.", "##.", "##.", "##.", "##.", "##.", ".##"],
  U: ["##...##", "##...##", "##...##", "##...##", "##...##", "##...##", "##...##", "##...##", ".#####."],
  S: [".######", "##.....", "##.....", "##.....", ".#####.", ".....##", ".....##", ".....##", "######."],
  h: ["##....", "##....", "#####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##"],
  n: ["#####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##"],
  p: ["#####.", "##..##", "##..##", "##..##", "##..##", "#####.", "##....", "##....", "##...."],
  x: ["##..##", "##..##", ".####.", "..##..", ".####.", "##..##", "##..##"],
  f: ["..###", ".##..", "#####", ".##..", ".##..", ".##..", ".##..", ".##..", ".##.."],
};

/** @type {Face} */
export const REGULAR = {
  "0": [".###.", "##.##", "##.##", "##.##", "##.##", "##.##", ".###."],
  "1": [".##", "###", ".##", ".##", ".##", ".##", ".##"],
  "2": [".###.", "##.##", "...##", "..##.", ".##..", "##...", "#####"],
  "3": ["####.", "...##", "...##", ".###.", "...##", "...##", "####."],
  "4": ["...##", "..###", ".#.##", "##.##", "#####", "...##", "...##"],
  "5": ["#####", "##...", "####.", "...##", "...##", "##.##", ".###."],
  "6": [".###.", "##...", "####.", "##.##", "##.##", "##.##", ".###."],
  "7": ["#####", "...##", "..##.", "..##.", ".##..", ".##..", ".##.."],
  "8": [".###.", "##.##", "##.##", ".###.", "##.##", "##.##", ".###."],
  "9": [".###.", "##.##", "##.##", ".####", "...##", "...##", ".###."],
  d: ["...##", "...##", ".####", "##.##", "##.##", "##.##", ".####"],
  i: ["##", "..", "##", "##", "##", "##", "##"],
  s: [".####", "##...", ".###.", "...##", "####."],
  c: [".###", "##..", "##..", "##..", ".###"],
  o: [".###.", "##.##", "##.##", "##.##", ".###."],
  "·": ["##", "##", "..", ".."],
  " ": ["....", "...."],
  r: ["##.#", "####", "##..", "##..", "##.."],
  e: [".###.", "##.##", "#####", "##...", ".####"],
};

/**
 * @param {string} letter
 * @param {Face} face
 */
const glyph = (letter, face) => (Object.hasOwn(face, letter) ? face[letter] : BLANK);

/**
 * @param {string} text
 * @param {Face} face
 */
export const covers = (text, face) => [...text].every((letter) => letter === " " || Object.hasOwn(face, letter));

/**
 * @param {string} text
 * @param {Face} face
 */
export const advance = (text, face) => [...text].reduce((cells, letter) => cells + glyph(letter, face)[0].length + 1, 0);

/**
 * @param {Brush} brush
 * @param {string} text
 * @param {Face} face
 * @param {number} x
 * @param {number} baseline
 * @param {number} color
 */
export function write(brush, text, face, x, baseline, color) {
  let pen = x;
  for (const letter of text) {
    const rows = glyph(letter, face), top = baseline - rows.length + (BELOW[letter] ?? 0);
    rows.forEach((row, j) => {
      [...row].forEach((bit, i) => {
        if (bit === "#") dot(brush, pen + i, top + j, color);
      });
    });
    pen += rows[0].length + 1;
  }
  return pen;
}
