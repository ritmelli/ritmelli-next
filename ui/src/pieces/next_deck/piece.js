import { notice } from "../../notice.js";
import { dress } from "../../pixel/sheets/deck.js";
import { since, untilCross } from "../deck/air.js";
import { bpmText, speedText, tempoOf } from "../tempo.js";

/** @import { Tools } from "../../main.js" */
/** @import { Reply } from "../../send.js" */
/** @import { Shown } from "../deck/tonearm.js" */

const MARKUP = `<p class="status"></p>
<h2 class="title"><span class="marquee"><span></span></span></h2>
<p class="channel"><span></span></p>
<p class="tempo"><span class="unit"></span> <b></b> <span class="speed"></span></p>
<div class="time">
<span class="elapsed">0:00</span>
<input class="bar" type="range" min="0" max="0" step="any" value="0" tabindex="-1" aria-hidden="true" disabled>
<span class="length">0:00</span>
</div>
<div class="buttons">
<button class="previous" type="button" disabled><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="5.5" width="2.4" height="13" rx="1" fill="currentColor"/><path d="M19 6.3v11.4a.9.9 0 0 1-1.4.73l-8-5.7a.9.9 0 0 1 0-1.46l8-5.7a.9.9 0 0 1 1.4.73z" fill="currentColor"/></svg></button>
<button class="toggle" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" fill="currentColor"/></svg></button>
<button class="next" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="16.6" y="5.5" width="2.4" height="13" rx="1" fill="currentColor"/><path d="M5 6.3v11.4a.9.9 0 0 0 1.4.73l8-5.7a.9.9 0 0 0 0-1.46l-8-5.7A.9.9 0 0 0 5 6.3z" fill="currentColor"/></svg></button>
</div>
<span class="side" aria-hidden="true"></span>
<p class="error" hidden></p>`;
const TOPIC = / - Topic$/;

const sheet = Object.assign(document.createElement("link"), { rel: "stylesheet" });
sheet.href = new URL("piece.css", import.meta.url).href;
document.head.append(sheet);

/** @param {number} seconds */
function clock(seconds) {
  const whole = Math.floor(seconds);
  const [hours, minutes] = [Math.floor(whole / 3600), Math.floor((whole % 3600) / 60)];
  const rest = String(whole % 60).padStart(2, "0");
  return hours ? `${hours}:${String(minutes).padStart(2, "0")}:${rest}` : `${minutes}:${rest}`;
}

/**
 * @param {Element} node
 * @param {string} text
 */
function write(node, text) {
  if (node.textContent !== text) node.textContent = text;
}

/** @param {Reply} reply */
function told(reply) {
  if (!reply.ok) notice(reply.error);
}

/**
 * The track going out, from the handover to the end of its fade: the last of the history, at the second that the plan
 * which brought the track on air gives it for the second the deck is at now, and the speed it plays at.
 * @param {Tools["mirror"]} mirror
 */
function outgoing(mirror) {
  const { playback, queue, transition } = mirror.state;
  const plan = transition?.done, track = queue?.history?.at(-1);
  if (!plan || !track) return null;
  const { frame = 0, seconds = 0 } = playback?.anchor ?? {};
  const heard = mirror.meter;
  const status = playback?.status ?? "idle";
  if (status !== "playing" && status !== "paused") return null;
  const now = status === "playing" && heard !== null && heard.frame >= frame ? heard.seconds : seconds;
  const out = since(plan, now);
  if (out > untilCross(plan) + plan.fade_out) return null;
  const played = Math.min(plan.at + plan.speed_out * Math.max(0, out), track.duration ?? Infinity);
  return { track, status, seconds: played, speed: plan.speed_out };
}

/**
 * The next deck: the first of the queue on a turntable that stands, or the track going out while it still sounds.
 * It moves to the other side of the deck at each handover, the new plan in done: data-left says it is on the left,
 * and its side shows A there, else B. A page that opens while a track goes out starts with the sides swapped.
 * Its tempo: while a track goes out, the grid of that track in the plan done, with the speed it plays the overlap at,
 * else its tempo; else the grid of the next one in the plan coming, with the speed it starts at, else its tempo.
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  root.innerHTML = MARKUP;
  root.setAttribute("aria-label", t("next_deck.label"));
  /** @param {string} name */
  const part = (name) => /** @type {HTMLElement} */ (root.querySelector(`.${name}`));
  const bar = /** @type {HTMLInputElement} */ (part("bar"));
  const [play, remove] = /** @type {HTMLButtonElement[]} */ ([part("toggle"), part("next")]);
  const bpmPart = /** @type {HTMLElement} */ (root.querySelector(".tempo b"));
  /** @type {Shown} */
  let shown = { track: null, status: "idle" };
  /** @type {string | null} */
  let seen = null;
  let left = false;
  let qid = "";
  const repaint = dress(root, () => shown);

  function draw() {
    const { queue, transition } = mirror.state;
    const going = outgoing(mirror);
    if (transition) {
      const plan = JSON.stringify(transition.done ?? null);
      if (seen === null ? going : transition.done && plan !== seen) left = !left;
      seen = plan;
    }
    root.toggleAttribute("data-left", left);
    write(part("side"), left ? "A" : "B");
    const next = queue?.items[0] ?? null;
    const track = going?.track ?? next;
    const drawn = JSON.stringify(shown);
    shown = { track, status: going?.status ?? "idle" };
    root.dataset.status = shown.status;
    qid = next?.qid ?? "";
    write(part("status"), t(`next_deck.status.${going ? "outgoing" : next ? "next" : "empty"}`));
    write(/** @type {Element} */ (part("marquee").firstElementChild), track?.title ?? t("next_deck.none"));
    part("title").title = track?.title ?? "";
    const channel = track ? (track.channel || t("next_deck.no_channel")).replace(TOPIC, "") : t("next_deck.hint");
    write(/** @type {Element} */ (part("channel").firstElementChild), channel);
    const [seconds, length] = [going?.seconds ?? 0, track?.duration ?? 0];
    bar.max = String(length);
    bar.value = String(seconds);
    write(part("elapsed"), clock(seconds));
    write(part("length"), clock(length));
    play.disabled = remove.disabled = !next || Boolean(going);
    const { coming, done } = transition ?? {};
    const bpm = going
      ? done?.grid_out?.bpm ?? tempoOf(mirror.state, going.track.ref)
      : coming?.grid_in?.bpm ?? tempoOf(mirror.state, next?.ref ?? "");
    write(bpmPart, bpmText(bpm));
    write(part("speed"), speedText(going ? going.speed - 1 : coming ? coming.speed - 1 : 0));
    if (JSON.stringify(shown) !== drawn) repaint();
  }

  part("unit").textContent = t("next_deck.bpm");
  part("previous").title = t("next_deck.previous");
  play.title = t("next_deck.play_now");
  remove.title = t("next_deck.remove");
  play.addEventListener("click", () => send("skip", {}).then(told));
  remove.addEventListener("click", () => send("remove", { qid }).then(told));
  mirror.subscribe(draw);
  mirror.hear(draw);
  draw();
}
