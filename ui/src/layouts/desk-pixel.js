import { CELL, boxOf, paint } from "../pixel/engine.js";
import { BOLD, REGULAR, covers } from "../pixel/letters.js";
import { caseBody, casePlate, coversSmall, emptyQueue, shelfBoards, shelfPlate } from "../pixel/sheets/wall.js";

/** @import { Sheet } from "../pixel/engine.js" */

const ROUNDING = 1e-3;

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
  const from = boxOf(host), box = boxOf(part);
  const cells = (/** @type {number} */ px) => Math.round(px / CELL);
  return { x: cells(box.left - from.left), y: cells(box.top - from.top), width: cells(box.width), height: cells(box.height) };
}

/**
 * The plate of Up next with the count of the queue, painted again when the count changes. A letter that the faces lack,
 * in the title or in the count, leaves both in the HTML.
 * @param {HTMLElement} queue
 */
function plated(queue) {
  const title = /** @type {HTMLElement} */ (queue.querySelector("h2"));
  const count = /** @type {HTMLElement} */ (queue.querySelector(".count"));
  const again = () => {
    const [text, counted] = [title.textContent, count.textContent];
    if (bold(text) && covers(counted, REGULAR)) paint(title, casePlate(text, counted));
  };
  new MutationObserver(again).observe(count, { childList: true, characterData: true, subtree: true });
  again();
}

/**
 * The boards of the shelf under its records, measured at each paint, and painted again when a record comes, goes or
 * goes on the deck.
 * @param {HTMLElement} shelf
 */
function boarded(shelf) {
  const title = /** @type {HTMLElement} */ (shelf.querySelector(":scope > h2"));
  const records = /** @type {HTMLElement} */ (shelf.querySelector(".records"));
  /** @type {Sheet} */
  const sheet = (brush) => shelfBoards(cellsIn(shelf, title).y, [...records.children].map((li) => cellsIn(shelf, li)))(brush);
  const again = () => paint(shelf, sheet);
  new MutationObserver((changes) => {
    if (changes.some(({ type, target }) => type === "attributes" || target === records)) again();
  }).observe(records, { childList: true, subtree: true, attributeFilter: ["data-on-deck"] });
  again();
}

/**
 * The pixel art of the desk over its pieces: the plate and the boards of the shelf with its records, the plate with the
 * count and the body of the case of Up next, the line of an empty queue, and the search field that ends where the
 * shelf begins. On the two-deck desk the keys of the top take widths in whole cells, so their pixel mold stays sharp
 * at the scale of the desk, and share the part of the row that the search gives up at the shelf, as v0.7.0 did
 * (mesa-topo.js).
 * @param {HTMLElement} desk
 * @param {Record<string, HTMLElement>} places
 */
export function dress(desk, places) {
  dressed(places.shelf, ":scope > h2", bold, shelfPlate);
  plated(places.queue);
  dressed(places.queue, ".empty", coversSmall, emptyQueue);
  boarded(places.shelf);
  paint(places.queue, caseBody);
  const form = /** @type {HTMLFormElement} */ (places.search.querySelector("form"));
  const keys = [places.pairing, places.devices, places.shutdown].map(
    (place) => /** @type {HTMLElement} */ (place.querySelector(":scope > button")),
  );
  const fit = () => {
    form.style.flex = "";
    for (const key of keys) key.style.width = "";
    const staged = Boolean(getComputedStyle(desk).getPropertyValue("--desk-width"));
    if (staged) {
      for (const key of keys) {
        key.style.width = `${CELL * Math.ceil(parseFloat(getComputedStyle(key).width) / CELL - ROUNDING)}px`;
      }
    }
    const { left, width } = boxOf(form);
    const target = boxOf(places.shelf).left - left;
    if (target >= width) return;
    const edge = staged ? CELL * Math.round(target / CELL) : target;
    form.style.flex = `0 0 ${edge}px`;
    if (!staged) return;
    let rest = CELL * Math.floor((width - edge) / CELL);
    keys.forEach((key, at) => {
      const more = CELL * Math.round(rest / CELL / (keys.length - at));
      rest -= more;
      key.style.width = `${parseFloat(key.style.width) + more}px`;
    });
  };
  new ResizeObserver(fit).observe(desk);
  document.fonts.ready.then(fit);
}
