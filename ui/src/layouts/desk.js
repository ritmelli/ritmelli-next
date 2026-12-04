import { mount as deck } from "../pieces/deck/piece.js";
import { mount as devices } from "../pieces/devices/piece.js";
import { mount as effects } from "../pieces/effects/piece.js";
import { mount as mix } from "../pieces/mix/piece.js";
import { mount as nextDeck } from "../pieces/next_deck/piece.js";
import { mount as offline } from "../pieces/offline/piece.js";
import { mount as pairing } from "../pieces/pairing/piece.js";
import { mount as queue } from "../pieces/queue/piece.js";
import { mount as search } from "../pieces/search/piece.js";
import { mount as shelf } from "../pieces/shelf/piece.js";
import { mount as shutdown } from "../pieces/shutdown/piece.js";
import { mount as usage } from "../pieces/usage/piece.js";
import { mount as visor } from "../pieces/visor/piece.js";
import { mount as welcome } from "../pieces/welcome/piece.js";
import { dress } from "./desk-pixel.js";

/** @import { Tools } from "../main.js" */

const AREAS = {
  top: ["search", "pairing", "devices", "shutdown"],
  turntable: ["deck", "next_deck", "visor"],
  receiver: ["mix", "effects"],
  wall: ["queue", "shelf"],
};
const OVER = ["welcome", "usage", "offline"];

const sheet = Object.assign(document.createElement("link"), {
  rel: "stylesheet",
  href: new URL("desk.css", import.meta.url).href,
});
document.head.append(sheet);
await new Promise((done) => {
  sheet.onload = sheet.onerror = done;
});

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  const ids = [...Object.values(AREAS).flat(), ...OVER];
  const places = Object.fromEntries(ids.map((id) => [id, Object.assign(document.createElement("section"), { id })]));
  const desk = Object.assign(document.createElement("div"), { className: "desk" });
  for (const [name, inside] of Object.entries(AREAS)) {
    const area = Object.assign(document.createElement("div"), { className: name });
    area.append(...inside.map((id) => places[id]));
    desk.append(area);
  }
  root.append(desk, ...OVER.map((id) => places[id]));
  deck(places.deck, tools);
  devices(places.devices, tools);
  effects(places.effects, tools);
  mix(places.mix, tools);
  nextDeck(places.next_deck, tools);
  offline(places.offline, tools);
  pairing(places.pairing, tools);
  queue(places.queue, tools);
  search(places.search, tools);
  shelf(places.shelf, tools);
  shutdown(places.shutdown, tools);
  welcome(places.welcome, tools);
  usage(places.usage, tools);
  visor(places.visor, tools);
  dress(desk, places);
}
