import { mount as mix } from "../pieces/mix/piece.js";

/** @import { Tools } from "../main.js" */

const PLACES = ["deck", "queue", "search", "mix", "shelf", "pairing", "welcome", "usage", "offline", "shutdown"];

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  root.append(...PLACES.map((id) => Object.assign(document.createElement("section"), { id })));
  mix(/** @type {HTMLElement} */ (root.querySelector("#mix")), tools);
}
