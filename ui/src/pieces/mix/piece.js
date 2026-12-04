import { notice } from "../../notice.js";
import * as pixel from "../../pixel/engine.js";
import { mixer } from "../../pixel/sheets/mix.js";
import { clock, crossed, position, since } from "../deck/air.js";

/** @import { Tools } from "../../main.js" */
/** @import { Reply } from "../../send.js" */

const HOLD_MS = 900;
const EVERY_MS = 110;
const THUMB_PX = 16;
const UPRIGHT_THUMB_PX = 24;
const FINGER_PX = 24;
const MINUS = "−";
const DEFAULT_MIX = { volume: 0.6, monitor_volume: 0.6, monitor: true, auto_level: true };
const DEFAULT_VOICE = { mic_volume: 1, muted: false };
const MARKUP = `
<button class="mute" type="button" data-text="mix.mute"></button>
<div class="volume"><label for="mix-volume" data-text="mix.volume"></label><output for="mix-volume"></output>
<input id="mix-volume" type="range" min="0" max="100"></div>
<div class="monitor-volume"><label for="mix-monitor-volume" data-text="mix.monitor_volume"></label>
<output for="mix-monitor-volume"></output><input id="mix-monitor-volume" type="range" min="0" max="100"></div>
<div class="mic-volume">
<label for="mix-mic-volume" data-text="mix.mic_volume"><small data-text="mix.mic_volume_where"></small></label>
<output for="mix-mic-volume"></output><input id="mix-mic-volume" type="range" min="0" max="100"></div>
<button class="auto-level" type="button" aria-describedby="mix-auto-level" data-text="mix.auto_level"></button>
<p id="mix-auto-level"></p>
<figure class="crossfader" role="img" hidden>
<span class="side">A</span><span class="rail"><span class="knob"></span></span><span class="side">B</span></figure>
<p class="automatic" hidden><span class="lamp"></span><span data-text="mix.automatic"></span><span class="countdown"></span></p>`;

/** @param {Reply} reply */
function answered(reply) {
  if (!reply.ok) notice(reply.error);
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  const sheet = { rel: "stylesheet", href: new URL("piece.css", import.meta.url).href };
  document.head.append(Object.assign(document.createElement("link"), sheet));
  root.setAttribute("aria-label", t("mix.label"));
  root.innerHTML = MARKUP;
  for (const each of /** @type {NodeListOf<HTMLElement>} */ (root.querySelectorAll("[data-text]"))) {
    each.prepend(t(/** @type {string} */ (each.dataset.text)));
  }
  const art = root.closest(".receiver") ? () => pixel.paint(root, mixer(root)) : () => {};
  const [mute, autoLevel] = root.querySelectorAll("button");
  const autoLevelSaid = /** @type {HTMLElement} */ (root.querySelector("#mix-auto-level"));
  const crossfader = /** @type {HTMLElement} */ (root.querySelector(".crossfader"));
  const sides = crossfader.querySelectorAll(".side");
  const plate = /** @type {HTMLElement} */ (root.querySelector(".automatic"));
  const countdown = /** @type {HTMLElement} */ (plate.querySelector(".countdown"));
  let onAir = 0;
  /** @type {string | undefined} */
  let brought;
  const decibels = new Intl.NumberFormat(document.documentElement.lang, {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  });
  const now = () => ({ mix: mirror.state.mix ?? DEFAULT_MIX, voice: mirror.state.voice ?? DEFAULT_VOICE });
  /** @type {Record<string, number>} */
  const sentAt = {};
  /** @type {Record<string, number>} */
  const later = {};
  /** @type {(() => void)[]} */
  const faders = [];

  /**
   * @param {string} name
   * @param {() => Promise<Reply>} sending
   */
  function soon(name, sending) {
    clearTimeout(later[name]);
    const go = () => {
      sentAt[name] = Date.now();
      sending().then(answered);
    };
    if (Date.now() - (sentAt[name] ?? 0) > EVERY_MS) go();
    else later[name] = setTimeout(go, EVERY_MS);
  }

  /** @param {number} gain */
  function gainDb(gain) {
    if (gain <= 0) return t("mix.gain_muted");
    return t("mix.gain_db", { db: decibels.format(20 * Math.log10(gain)).replace("-", MINUS) });
  }

  /**
   * @param {string} name
   * @param {boolean} cubed
   * @param {() => number} read
   * @param {(gain: number) => void} moved
   */
  function fader(name, cubed, read, moved) {
    const range = /** @type {HTMLInputElement} */ (root.querySelector(`.${name} input`));
    const shown = /** @type {HTMLOutputElement} */ (root.querySelector(`.${name} output`));
    let held = false;
    let release = 0;
    let offThumb = false;
    /** @param {number} gain */
    const paint = (gain) => {
      shown.textContent = `${range.value}%`;
      range.style.setProperty("--p", `${range.value}%`);
      if (cubed) range.setAttribute("aria-valuetext", `${range.value}%, ${gainDb(gain)}`);
    };
    const fromState = () => {
      const gain = read();
      range.value = String(Math.round((cubed ? Math.cbrt(gain) : gain) * 100));
      paint(gain);
    };
    range.addEventListener("pointerdown", (event) => {
      const box = range.getBoundingClientRect();
      const upright = box.height > box.width;
      const along = upright ? box.bottom - event.clientY : event.clientX - box.left;
      const size = upright ? UPRIGHT_THUMB_PX : THUMB_PX;
      const thumb = size / 2 + (Number(range.value) / 100) * ((upright ? box.height : box.width) - size);
      offThumb = event.pointerType === "touch" && Math.abs(along - thumb) > FINGER_PX;
    });
    range.addEventListener("keydown", () => {
      offThumb = false;
    });
    range.addEventListener("change", () => {
      if (offThumb) fromState();
    });
    range.addEventListener("input", () => {
      if (offThumb) {
        fromState();
        return;
      }
      held = true;
      clearTimeout(release);
      release = setTimeout(() => {
        held = false;
        draw();
      }, HOLD_MS);
      const gain = (Number(range.value) / 100) ** (cubed ? 3 : 1);
      paint(gain);
      moved(gain);
      art();
    });
    faders.push(() => {
      if (!held) fromState();
    });
  }

  /** @param {boolean} on */
  function autoLevelText(on) {
    if (!on) return t("mix.auto_level_off");
    const gain = mirror.state.playback?.gain_db;
    if (!gain) return t("mix.auto_level_on");
    const moved = t(gain > 0 ? "mix.auto_level_up" : "mix.auto_level_down", { db: decibels.format(Math.abs(gain)) });
    return `${t("mix.auto_level_on")} ${moved}`;
  }

  function travel() {
    const { playback, queue, transition } = mirror.state;
    const { coming, done } = transition ?? {};
    const at = position(mirror);
    const share = done ? crossed(done, since(done, at)) : null;
    const x = share === null ? onAir : onAir ? share : 1 - share;
    crossfader.style.setProperty("--x", x.toFixed(3));
    crossfader.setAttribute("aria-label", t("mix.crossfader", { a: Math.round((1 - x) * 100), b: Math.round(x * 100) }));
    sides.forEach((side, index) => side.toggleAttribute("data-on", index === onAir));
    const armed = Boolean(playback?.track && queue?.items.length && !playback.repeat);
    plate.toggleAttribute("data-lit", share !== null || armed);
    plate.toggleAttribute("data-blinking", share !== null);
    const time = clock(Math.max(0, (coming?.at ?? 0) - at));
    const text = coming ? t("mix.transition_in", { time }) : "";
    if (countdown.textContent !== text) countdown.textContent = text;
    plate.title = share !== null ? t("mix.automatic_happening")
      : coming ? t(coming.beat ? "mix.automatic_in_time" : "mix.automatic_in_volume", { time })
      : armed ? t("mix.automatic_armed")
      : playback?.track && playback.repeat ? t("mix.automatic_repeat") : t("mix.automatic_none");
  }

  function draw() {
    const { mix, voice } = now();
    for (const each of faders) each();
    mute.setAttribute("aria-pressed", String(voice.muted));
    autoLevel.setAttribute("aria-pressed", String(mix.auto_level));
    autoLevelSaid.textContent = autoLevelText(mix.auto_level);
    if (mirror.rev >= 0) {
      const done = JSON.stringify(mirror.state.transition?.done ?? null);
      if (brought !== undefined && done !== "null" && done !== brought) onAir = 1 - onAir;
      brought = done;
    }
    if (!crossfader.hidden) travel();
    art();
  }

  fader("volume", true, () => now().mix.volume, (level) => {
    soon("volume", () => send("volume", { level }));
  });
  fader(
    "monitor-volume",
    true,
    () => (now().mix.monitor ? now().mix.monitor_volume : 0),
    (level) => {
      soon("monitor_volume", () => send("monitor_volume", { level }));
      if (level > 0 && !now().mix.monitor) soon("monitor", () => send("monitor", { on: true }));
    },
  );
  fader("mic-volume", false, () => now().voice.mic_volume, (level) => {
    soon("mic_volume", () => send("mic_volume", { level }));
  });
  mute.addEventListener("click", () => send("mute", { on: !now().voice.muted }).then(answered));
  autoLevel.addEventListener("click", () => send("auto_level", { on: !now().mix.auto_level }).then(answered));
  crossfader.hidden = plate.hidden = !root.closest(".desk");
  root.addEventListener("focusin", art);
  root.addEventListener("focusout", art);
  mirror.subscribe(draw);
  mirror.hear(() => {
    if (!crossfader.hidden) travel();
  });
  draw();
}
