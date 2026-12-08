import { CELL, boxOf, paint } from "../pixel/engine.js";
import { BOLD, REGULAR, covers } from "../pixel/letters.js";
import { board } from "../pixel/sheets/board.js";
import {
  caseBody, casePlate, coversSmall, emptyQueue, shelfArrow, shelfBoards, shelfPlate, shelfPlateWidth,
} from "../pixel/sheets/wall.js";

/** @import { Sheet } from "../pixel/engine.js" */

const ROUNDING = 1e-3;
const TWO_DECK = "(min-width: 1400px) and (min-aspect-ratio: 20/19)";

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
 * A plate with its title and count, painted again when either changes while the page is shown and at least 900 px wide,
 * or when either holds again after a change. When a face lacks a letter of the title or of the count, the bare plate
 * stays without pixel letters and both show over it in HTML.
 * @param {HTMLElement} head
 * @param {(title?: string, count?: string) => Sheet} sheet
 * @param {((title: string, count: string) => number) | null} [width]
 */
function plated(head, sheet, width = null) {
  const title = /** @type {HTMLElement} */ (head.querySelector(":scope > h2"));
  const count = /** @type {HTMLElement} */ (head.querySelector(":scope > .count"));
  const plate = Object.assign(document.createElement("div"), { className: "plate" });
  title.before(plate);
  plate.append(title, count);
  const wide = matchMedia("(min-width: 900px)");
  let dirty = false;
  const again = () => {
    if (document.hidden || !wide.matches) {
      dirty = true;
      return;
    }
    dirty = false;
    const [text, counted] = [title.textContent, count.textContent];
    const fits = bold(text) && covers(counted, REGULAR);
    plate.toggleAttribute("data-drawn", fits);
    if (width) {
      if (fits) plate.style.setProperty("--plate-w", `${width(text, counted) * CELL}px`);
      else plate.style.removeProperty("--plate-w");
    }
    paint(plate, fits ? sheet(text, counted) : sheet());
  };
  const flush = () => {
    if (dirty) again();
  };
  document.addEventListener("visibilitychange", flush);
  wide.addEventListener("change", flush);
  const watch = new MutationObserver(again);
  for (const node of [title, count]) watch.observe(node, { childList: true, characterData: true, subtree: true });
  again();
}

/**
 * The boards of the shelf under its records, measured at each paint, and painted again when a record comes, goes or
 * goes on the deck on the one-deck desk. On the two-deck desk each record sits on its own cream card, so the sheet
 * paints only the wooden boards.
 * @param {HTMLElement} shelf
 */
function boarded(shelf) {
  const title = /** @type {HTMLElement} */ (shelf.querySelector(":scope > .plate"));
  const records = /** @type {HTMLElement} */ (shelf.querySelector(".records"));
  const wide = matchMedia("(min-width: 900px)");
  const twoDeck = matchMedia(TWO_DECK);
  /** @type {Sheet} */
  const sheet = (brush) => {
    const row = cellsIn(shelf, records);
    const shown = twoDeck.matches
      ? []
      : [...records.children].map((li) => cellsIn(shelf, li)).flatMap((box) => {
          const x = Math.max(box.x, row.x), end = Math.min(box.x + box.width, row.x + row.width);
          return end > x ? [{ ...box, x, width: end - x }] : [];
        });
    shelfBoards(cellsIn(shelf, title).y, shown)(brush);
  };
  let dirty = false;
  const repaint = () => {
    if (document.hidden || !wide.matches) {
      dirty = true;
      return;
    }
    dirty = false;
    paint(shelf, sheet);
  };
  const flush = () => {
    if (dirty) repaint();
  };
  const again = () => {
    if (!twoDeck.matches) repaint();
  };
  document.addEventListener("visibilitychange", flush);
  wide.addEventListener("change", flush);
  new MutationObserver((changes) => {
    if (changes.some(({ type, target }) => type === "attributes" || target === records)) again();
  }).observe(records, { childList: true, subtree: true, attributeFilter: ["data-on-deck"] });
  repaint();
}

/**
 * The pixel-art faces of the shelf end arrows on the two-deck desk, painted again when either toggles disabled while
 * the page is shown.
 * @param {HTMLElement} shelf
 */
function arrowed(shelf) {
  const twoDeck = matchMedia(TWO_DECK);
  for (const [selector, side] of /** @type {const} */ ([[".prev", -1], [".next", 1]])) {
    const arrow = /** @type {HTMLButtonElement} */ (shelf.querySelector(selector));
    let dirty = false;
    /** @type {boolean | null} */
    let shown = null;
    const again = () => {
      if (document.hidden || !twoDeck.matches) {
        dirty = true;
        return;
      }
      dirty = false;
      if (shown === arrow.disabled) return;
      shown = arrow.disabled;
      paint(arrow, shelfArrow(side, arrow.disabled));
    };
    const flush = () => {
      if (dirty) again();
    };
    document.addEventListener("visibilitychange", flush);
    twoDeck.addEventListener("change", flush);
    new MutationObserver(again).observe(arrow, { attributeFilter: ["disabled"] });
    again();
  }
}

/**
 * The pixel art of the desk over its pieces: the plate and the boards of the shelf with its records, the plate with the
 * count and the body of the case of Up next, the line of an empty queue, the felt and cables of the two-deck effect
 * board, and the search field that ends where the shelf begins. On the two-deck desk the keys of the top take widths in
 * whole cells, so their pixel mold stays sharp at the scale of the desk, and share the part of the row that the search
 * gives up at the shelf, as v0.7.0 did (mesa-topo.js).
 * @param {HTMLElement} desk
 * @param {Record<string, HTMLElement>} places
 */
export function dress(desk, places) {
  plated(places.shelf, shelfPlate, shelfPlateWidth);
  plated(/** @type {HTMLElement} */ (places.queue.querySelector("header")), casePlate);
  dressed(places.queue, ".empty", coversSmall, emptyQueue);
  boarded(places.shelf);
  arrowed(places.shelf);
  paint(places.queue, caseBody);
  board(desk, places.effects, places.mix, places.shelf);
  const form = /** @type {HTMLFormElement} */ (places.search.querySelector("form"));
  const keys = [places.mute, places.pairing, places.devices, places.shutdown].map(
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
  new MutationObserver(fit).observe(places.mute, { subtree: true, childList: true });
  document.fonts.ready.then(fit);
}
