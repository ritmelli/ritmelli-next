import { mount as offline } from "../pieces/offline/piece.js";
import { mount as usage } from "../pieces/usage/piece.js";
import { mount as welcome } from "../pieces/welcome/piece.js";

/** @import { Tools } from "../main.js" */

const PLACES = ["deck", "queue", "search", "mix", "shelf", "pairing", "welcome", "usage", "offline", "shutdown"];

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  const places = Object.fromEntries(PLACES.map((id) => [id, Object.assign(document.createElement("section"), { id })]));
  root.append(...Object.values(places));
  offline(places.offline, tools);
  welcome(places.welcome, tools);
  usage(places.usage, tools);
}
