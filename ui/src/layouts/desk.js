import { mount as queue } from "../pieces/queue/piece.js";

/** @import { Tools } from "../main.js" */

const PLACES = ["deck", "queue", "search", "mix", "shelf", "pairing", "welcome", "usage", "offline", "shutdown"];

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  root.append(...PLACES.map((id) => Object.assign(document.createElement("section"), { id })));
  queue(/** @type {HTMLElement} */ (root.querySelector("#queue")), tools);
}
