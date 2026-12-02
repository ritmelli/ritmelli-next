import { mount as deck } from "../pieces/deck/piece.js";

/** @import { Tools } from "../main.js" */

const PLACES = ["deck", "queue", "search", "mix", "shelf", "pairing", "welcome", "usage", "offline", "shutdown"];
/** @type {Record<string, (root: HTMLElement, tools: Tools) => void>} */
const PIECES = { deck };

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  for (const id of PLACES) {
    const place = root.appendChild(Object.assign(document.createElement("section"), { id }));
    PIECES[id]?.(place, tools);
  }
}
