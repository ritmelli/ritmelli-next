import { CELL, paint } from "../pixel/engine.js";
import { BOLD, covers } from "../pixel/letters.js";
import { caseBody, casePlate, coversSmall, coversTag, emptyQueue, shelfBoards, shelfPlate } from "../pixel/sheets/wall.js";

/** @import { Sheet } from "../pixel/engine.js" */
/** @import { Shelved } from "../pixel/sheets/wall.js" */

/** @param {string} text */
const bold = (text) => covers(text, BOLD);

/**
 * @param {HTMLElement} place
 * @param {string} selector
 * @param {(text: string) => boolean} covered
 * @param {(text: string) => Sheet} sheet
 */
function dressed(place, selector, covered, sheet) {
  const host = /** @type {HTMLElement} */ (place.querySelector(selector));
  const text = host.textContent;
  if (covered(text)) paint(host, sheet(text));
}

/**
 * Where a part sits in a host, in whole cells.
 * @param {Element} host
 * @param {Element} part
 */
function cellsIn(host, part) {
  const from = host.getBoundingClientRect(), box = part.getBoundingClientRect();
  const cells = (/** @type {number} */ px) => Math.round(px / CELL);
  return { x: cells(box.left - from.left), y: cells(box.top - from.top), width: cells(box.width), height: cells(box.height) };
}

/**
 * The boards of the shelf under its records, measured at each paint, and painted again when a record comes, goes or
 * goes on the deck. The line of the record on the deck is marked where its tag is drawn.
 * @param {HTMLElement} shelf
 */
function boarded(shelf) {
  const title = /** @type {HTMLElement} */ (shelf.querySelector(":scope > h2"));
  const records = /** @type {HTMLElement} */ (shelf.querySelector(".records"));
  /**
   * @param {Element} li
   * @returns {Shelved}
   */
  const shelved = (li) => {
    const key = li.querySelector(".key"), line = /** @type {HTMLElement} */ (li.querySelector(".on-deck"));
    const tagged = li.hasAttribute("data-on-deck") && coversTag(line.textContent);
    return {
      ...cellsIn(shelf, li),
      key: key && { ...cellsIn(shelf, key), digit: key.textContent },
      tag: tagged ? { y: cellsIn(shelf, line).y, text: line.textContent } : null,
    };
  };
  /** @type {Sheet} */
  const sheet = (brush) => shelfBoards(cellsIn(shelf, title).y, [...records.children].map(shelved))(brush);
  const again = () => {
    for (const line of records.querySelectorAll("[data-on-deck] .on-deck")) {
      line.toggleAttribute("data-drawn", coversTag(line.textContent));
    }
    paint(shelf, sheet);
  };
  new MutationObserver(again).observe(records, { childList: true, subtree: true, attributeFilter: ["data-on-deck"] });
  again();
}

/**
 * The pixel art of the desk over its pieces: the plate and the boards of the shelf with its records, the plate and the
 * body of the case of Up next, the line of an empty queue, and the search field that ends where the shelf begins.
 * @param {HTMLElement} desk
 * @param {Record<string, HTMLElement>} places
 */
export function dress(desk, places) {
  dressed(places.shelf, ":scope > h2", bold, shelfPlate);
  dressed(places.queue, "h2", bold, casePlate);
  dressed(places.queue, ".empty", coversSmall, emptyQueue);
  boarded(places.shelf);
  paint(places.queue, caseBody);
  const form = /** @type {HTMLFormElement} */ (places.search.querySelector("form"));
  const fit = () => {
    form.style.flex = "";
    const { left, width } = form.getBoundingClientRect();
    const target = places.shelf.getBoundingClientRect().left - left;
    if (target < width) form.style.flex = `0 0 ${target}px`;
  };
  new ResizeObserver(fit).observe(desk);
  document.fonts.ready.then(fit);
}
