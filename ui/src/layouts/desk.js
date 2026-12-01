import { mount as shutdown } from "../pieces/shutdown/piece.js";

/** @import { Tools } from "../main.js" */

const PLACES = ["deck", "queue", "search", "mix", "shelf", "pairing", "welcome", "usage", "offline", "shutdown"];
/** @type {Partial<Record<string, (root: HTMLElement, tools: Tools) => void>>} */
const PIECES = { shutdown };

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  for (const id of PLACES) {
    const place = Object.assign(document.createElement("section"), { id });
    root.append(place);
    PIECES[id]?.(place, tools);
  }
}
