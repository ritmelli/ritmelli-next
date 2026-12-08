import { notice, noticeDone } from "../notice.js";
import { mount as deck } from "../pieces/deck/piece.js";
import { mount as devices } from "../pieces/devices/piece.js";
import { mount as effects } from "../pieces/effects/piece.js";
import { mount as mix } from "../pieces/mix/piece.js";
import { mount as nextDeck } from "../pieces/next_deck/piece.js";
import { mount as offline } from "../pieces/offline/piece.js";
import { mount as pairing } from "../pieces/pairing/piece.js";
import { PRESSABLE, pressUnderFinger } from "../pieces/press.js";
import { mount as queue } from "../pieces/queue/piece.js";
import { mount as search } from "../pieces/search/piece.js";
import { mount as shelf } from "../pieces/shelf/piece.js";
import { mount as shutdown } from "../pieces/shutdown/piece.js";
import { mount as usage } from "../pieces/usage/piece.js";
import { mount as visor } from "../pieces/visor/piece.js";
import { mount as welcome } from "../pieces/welcome/piece.js";
import { CELL, scale } from "../pixel/engine.js";
import { deskCables } from "../pixel/sheets/cables.js";
import { dress } from "./desk-pixel.js";

/** @import { Tools } from "../main.js" */

const FOOT_PX = 14;
const PAST_MOST = 1.012;
const KEPT_LEAST = 0.9;
const ROUNDING = 1e-6;
const LINE_PX = 40;
const AREAS = {
  top: ["search", "mute", "pairing", "devices", "shutdown"],
  turntable: ["deck", "next_deck", "visor"],
  receiver: ["mix", "effects"],
  wall: ["queue", "shelf"],
};
const OVER = ["welcome", "usage", "offline"];
const MIC = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"
aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/>
<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/><path class="slash" d="M4 4l16 16" stroke-width="2.2"/></svg>`;

const sheet = Object.assign(document.createElement("link"), {
  rel: "stylesheet",
  href: new URL("desk.css", import.meta.url).href,
});
document.head.append(sheet);
await new Promise((done) => {
  sheet.onload = sheet.onerror = done;
});

/**
 * Scales the two-deck desk to the window, as v0.7.0 scaled its stage (desk-scale.js): desk.css lays that desk out at
 * --desk-width x --desk-height, and this centers it at the scale that fits. When it can, the scale puts a whole number
 * of screen pixels in each cell of the pixel art, so the art stays sharp: the number above, while the desk then passes
 * the window by PAST_MOST at most, which cuts only its padding; else the number below, while the desk keeps KEPT_LEAST
 * of its size; else the exact fit. The number below and the exact fit keep FOOT_PX of the window under the desk. The
 * desk sits one cell left of the middle, as the shadows of its pieces fall to the right.
 * @param {HTMLElement} desk
 */
function scaled(desk) {
  const fit = () => {
    const style = getComputedStyle(desk);
    const width = parseFloat(style.getPropertyValue("--desk-width"));
    const height = parseFloat(style.getPropertyValue("--desk-height"));
    if (!width) {
      Object.assign(scale, { factor: 1, left: 0, top: 0 });
      return;
    }
    const ratio = devicePixelRatio, exact = Math.min(innerWidth / width, innerHeight / height);
    const footed = Math.min(innerWidth / width, innerHeight / (height + FOOT_PX));
    const above = Math.ceil(CELL * exact * ratio - ROUNDING), below = Math.floor(CELL * footed * ratio + ROUNDING);
    const factor = above / (CELL * exact * ratio) <= PAST_MOST ? above / (CELL * ratio)
      : below / (CELL * footed * ratio) >= KEPT_LEAST ? below / (CELL * ratio) : footed;
    const whole = (/** @type {number} */ px) => Math.round(px * ratio) / ratio;
    const foot = Math.max(0, Math.min(FOOT_PX, innerHeight / factor - height));
    const left = whole((innerWidth - width * factor) / 2 - CELL * factor);
    Object.assign(scale, { factor, left, top: whole((innerHeight - (height + foot) * factor) / 2) });
    desk.style.setProperty("--desk-scale", String(factor));
    desk.style.setProperty("--desk-left", `${scale.left}px`);
    desk.style.setProperty("--desk-top", `${scale.top}px`);
  };
  addEventListener("resize", fit);
  fit();
}

/**
 * The mouse wheel, which scrolls up and down, runs a row that overflows to the side, as v0.7.0 ran the shelf of its
 * DJ desk (ui-events.js).
 * @param {HTMLElement} row
 */
function sideways(row) {
  row.addEventListener("wheel", (event) => {
    if (event.ctrlKey || Math.abs(event.deltaY) <= Math.abs(event.deltaX) || row.scrollWidth <= row.clientWidth + 1) return;
    event.preventDefault();
    row.scrollLeft += event.deltaY * (event.deltaMode === 1 ? LINE_PX : event.deltaMode === 2 ? row.clientWidth : 1);
  }, { passive: false });
}

/**
 * The Mute voice key of the top bar, as v0.7.0 put it beside the other keys of the desk (index.html, receiver.js).
 * @param {HTMLElement} place
 * @param {Tools} tools
 */
function muteVoice(place, { send, mirror, t }) {
  const button = Object.assign(document.createElement("button"), { type: "button", innerHTML: `${MIC}<span></span>` });
  const label = /** @type {HTMLElement} */ (button.querySelector("span"));
  place.append(button);
  function draw() {
    const muted = Boolean(mirror.state.voice?.muted);
    const text = t(muted ? "top.muted" : "bar.mute");
    button.setAttribute("aria-pressed", String(muted));
    button.title = t(muted ? "top.muted_click" : "bar.mute");
    if (label.textContent !== text) label.textContent = text;
  }
  button.addEventListener("click", async () => {
    const on = !mirror.state.voice?.muted;
    const reply = await send("mute", { on });
    if (!reply.ok) notice(reply.error);
    else noticeDone(t(on ? "bar.muted_notice" : "bar.back_notice"));
  });
  mirror.subscribe(draw);
  draw();
}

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
  scaled(desk);
  deck(places.deck, tools);
  devices(places.devices, tools);
  effects(places.effects, tools);
  mix(places.mix, tools);
  muteVoice(places.mute, tools);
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
  deskCables(desk, places.deck, places.mix);
  pressUnderFinger(desk, "#mute > button, #pairing-open, #devices > button, #shutdown > button");
  pressUnderFinger(root, PRESSABLE);
  sideways(/** @type {HTMLElement} */ (places.shelf.querySelector(".records")));
}
