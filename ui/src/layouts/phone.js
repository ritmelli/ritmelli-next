import { mount as mix } from "../pieces/mix/piece.js";

/** @import { Tools } from "../main.js" */

const PLACES = ["search", "shelf", "queue", "deck", "mix", "bar", "offline"];

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  root.append(...PLACES.map((id) => Object.assign(document.createElement("section"), { id })));
  mix(/** @type {HTMLElement} */ (root.querySelector("#mix")), tools);
}
