import { paint } from "../pixel/engine.js";
import { BOLD, covers } from "../pixel/letters.js";
import { casePlate, coversSmall, emptyNotice, shelfPlate } from "../pixel/sheets/wall.js";

/** @import { Sheet } from "../pixel/engine.js" */

const NARROWEST_SEARCH_PX = 200;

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
 * The pixel art of the desk over its pieces: the plates of the shelf and of Up next, the notice of an empty queue, and
 * the search field that ends where the shelf begins.
 * @param {HTMLElement} desk
 * @param {Record<string, HTMLElement>} places
 */
export function dress(desk, places) {
  dressed(places.shelf, ":scope > h2", bold, shelfPlate);
  dressed(places.queue, "h2", bold, casePlate);
  dressed(places.queue, ".empty", coversSmall, emptyNotice);
  const form = /** @type {HTMLFormElement} */ (places.search.querySelector("form"));
  const fit = () => {
    form.style.flex = "";
    const { left, width } = form.getBoundingClientRect();
    const target = places.shelf.getBoundingClientRect().left - left;
    if (target >= NARROWEST_SEARCH_PX && target < width) form.style.flex = `0 0 ${target}px`;
  };
  new ResizeObserver(fit).observe(desk);
  document.fonts.ready.then(fit);
}
