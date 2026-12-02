import { mount as mix } from "../pieces/mix/piece.js";
import { mount as offline } from "../pieces/offline/piece.js";
import { mount as queue } from "../pieces/queue/piece.js";
import { mount as search } from "../pieces/search/piece.js";
import { mount as shelf } from "../pieces/shelf/piece.js";
import { mount as shutdown } from "../pieces/shutdown/piece.js";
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
  mix(places.mix, tools);
  offline(places.offline, tools);
  queue(places.queue, tools);
  search(places.search, tools);
  shelf(places.shelf, tools);
  shutdown(places.shutdown, tools);
  welcome(places.welcome, tools);
  usage(places.usage, tools);
}
