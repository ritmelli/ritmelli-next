import { mount as queue } from "../pieces/queue/piece.js";

/** @import { Tools } from "../main.js" */

const PLACES = ["search", "shelf", "queue", "deck", "mix", "bar", "offline"];

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  root.append(...PLACES.map((id) => Object.assign(document.createElement("section"), { id })));
  queue(/** @type {HTMLElement} */ (root.querySelector("#queue")), tools);
}
