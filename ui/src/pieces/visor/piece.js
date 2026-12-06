import { notice } from "../../notice.js";
import { CELL, dot, paint, rgb, scale } from "../../pixel/engine.js";
import { dress } from "../../pixel/sheets/visor.js";
import { untilCross } from "../deck/air.js";
import { bpmText, tempoOf } from "../tempo.js";

/** @import { EffectsGrid, EffectsPlan } from "../../contract.js" */
/** @import { Tools } from "../../main.js" */
/** @import { Brush } from "../../pixel/engine.js" */
/** @typedef {readonly [number, number, number]} Color */
/** @typedef {ReturnType<typeof shaped> & {ref: string}} Wave */
/** @typedef {{shape: Wave | null, seconds: number, gain: number, base: readonly Color[]}} Side */
/**
 * @typedef {{plan: EffectsPlan | null, now: number, out: Wave | null, into: Wave | null, handed: boolean,
 *   secondOf: (u: number) => number}} View
 */

const STEP_S = 1 / 30;
const WHOLE_S = 1;
const AGAIN_MS = 2000;
const NEAR_S = 10;
const DRAG_PX = 3;
const LOUD_SHARE = 0.05;
const TURN_S = 1.2;
const TURNS = 12;
const LEVELS = 8;
const PITCHED_PCT = 0.05;
const SLOWEST = 0.9;
const HALVINGS = 40;
const STILL_S = 0.015;
const LEAP_S = 0.25;
const LEAP_WAIT_MS = 250;
const HANDOVER_S = 1;
const NUDGE = 0.1;
const NUDGE_S = 1;
/** @type {Color} */
const DARK = [11, 8, 7];
const BACKGROUND = rgb(...DARK);
const AXIS = rgb(46, 34, 25);
const BOTH = rgb(16, 24, 26);
const NEEDLE = rgb(255, 246, 228);
/** @type {readonly Color[]} */
const AMBER = [[168, 84, 22], [243, 167, 60], [255, 228, 170]];
/** @type {readonly Color[]} */
const CYAN = [[24, 104, 134], [58, 194, 222], [204, 246, 255]];
/** @type {Color} */
const BEAT = [255, 236, 204];
/** @type {Color} */
const BEAT_IN = [210, 250, 255];
const AMPLITUDE = Float32Array.from({ length: 256 }, (_, byte) => (byte ? 10 ** (byte / 85 - 3) : 0));
/** @type {Map<string, number[][]>} */
const palettes = new Map();

const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const sheet = Object.assign(document.createElement("link"), {
  rel: "stylesheet",
  href: new URL("piece.css", import.meta.url).href,
});
document.head.append(sheet);
await new Promise((done) => {
  sheet.onload = sheet.onerror = done;
});

/** @param {number} seconds */
function clock(seconds) {
  const whole = Math.max(0, Math.floor(seconds));
  const rest = `${Math.floor(whole / 60) % 60}:${String(whole % 60).padStart(2, "0")}`;
  return whole < 3600 ? rest : `${Math.floor(whole / 3600)}:${rest.padStart(5, "0")}`;
}

/** @param {string} columns */
function shaped(columns) {
  const bytes = Uint8Array.from(atob(columns), (letter) => letter.charCodeAt(0));
  const count = Math.floor(bytes.length / 3);
  const loudest = new Uint32Array(256);
  for (let i = 0; i < count; i++) loudest[Math.max(bytes[3 * i], bytes[3 * i + 1], bytes[3 * i + 2])]++;
  let top = 255;
  for (let sum = 0; top > 0 && sum < count * LOUD_SHARE; top--) sum += loudest[top];
  const ceiling = Math.max(AMPLITUDE[top], 1e-3);
  return { bytes, count, height: AMPLITUDE.map((amplitude) => Math.min(1, amplitude / ceiling) ** 0.8) };
}

/** @param {number} value */
const part = (value) => Math.min(Math.max(value, 0), 1);

/**
 * @param {Color} from
 * @param {Color} to
 * @param {number} share
 * @returns {Color}
 */
function blend(from, to, share) {
  const [r, g, b] = from.map((each, i) => Math.round(each + (to[i] - each) * share));
  return [r, g, b];
}

/**
 * @param {readonly Color[]} base
 * @param {number} gain
 */
function palette(base, gain) {
  const level = Math.round(part(gain) * LEVELS);
  const key = `${base} ${level}`;
  let colors = palettes.get(key);
  if (!colors) {
    const share = 0.45 + (0.55 * level) / LEVELS;
    const dim = [blend(base[0], DARK, 0.45), blend(base[1], DARK, 0.5), blend(base[1], DARK, 0.28)];
    colors = [base, dim].map((tones) => tones.map((tone) => rgb(...blend(DARK, tone, share))));
    palettes.set(key, colors);
  }
  return colors;
}

/**
 * @param {EffectsPlan} plan
 * @param {number} u
 */
function reach(plan, u) {
  const { speed, held, ramp, lift } = plan;
  if (u <= held) return u > 0 ? speed * u : u;
  const r = Math.min(u - held, ramp);
  const bent = r && lift * (r / 2 + (ramp / (2 * Math.PI)) * Math.sin((Math.PI * r) / ramp));
  return speed * held + (u - held) + bent;
}

/**
 * Where `curve`, which only grows, reaches `value` between `low` and `high`.
 * @param {(u: number) => number} curve
 * @param {number} value
 * @param {number} low
 * @param {number} high
 */
function inverse(curve, value, low, high) {
  for (let i = 0; i < HALVINGS; i++) {
    const middle = (low + high) / 2;
    if (curve(middle) < value) low = middle;
    else high = middle;
  }
  return (low + high) / 2;
}

/**
 * @param {EffectsPlan} plan
 * @param {number} seconds
 */
function behind(plan, seconds) {
  return seconds <= 0 ? seconds : inverse((u) => reach(plan, u), seconds, 0, seconds / SLOWEST + 1);
}

/**
 * The seconds of output after `at` when the outgoing ramp starts: it ends before `at`, and from its end the outgoing
 * track plays at `speed_out`.
 * @param {EffectsPlan} plan
 */
function rampFrom(plan) {
  const { at, speed_out: speed, ramp_out: ramp, ramp_out_at: from } = plan;
  return (from + (ramp * (1 + speed)) / 2 - at) / speed - ramp;
}

/**
 * The second of the outgoing track `u` seconds of output after `at`: at 1 until `ramp_out_at`, from 1 to `speed_out`
 * on a half cosine of `ramp_out`, and at `speed_out` from there.
 * @param {EffectsPlan} plan
 * @param {number} u
 */
function outgoing(plan, u) {
  const { at, speed_out: speed, ramp_out: ramp, ramp_out_at: from } = plan;
  const r = u - rampFrom(plan);
  if (r <= 0) return from + r;
  if (r >= ramp) return at + speed * u;
  return from + r + (speed - 1) * (r / 2 - (ramp / (2 * Math.PI)) * Math.sin((Math.PI * r) / ramp));
}

/**
 * The seconds of output after `at` when the outgoing track is at `second`.
 * @param {EffectsPlan} plan
 * @param {number} second
 */
function outputAt(plan, second) {
  const { at, speed_out: speed, ramp_out: ramp, ramp_out_at: from } = plan;
  const first = rampFrom(plan);
  if (second <= from) return first + second - from;
  if (second >= from + (ramp * (1 + speed)) / 2) return (second - at) / speed;
  return inverse((u) => outgoing(plan, u), second, first, first + ramp);
}

/**
 * @param {EffectsPlan} plan
 * @param {number} u
 */
function gains(plan, u) {
  const cross = untilCross(plan);
  const fall = part((u - cross - plan.hold_out) / Math.max(1e-3, plan.fade_out - plan.hold_out));
  const rise = part((u - cross) / Math.max(1e-3, plan.fade_in));
  const climb = part((u - cross - plan.fade_in) / Math.max(1e-3, plan.full_at - plan.fade_in));
  return [Math.cos((fall * Math.PI) / 2), plan.in_level * Math.sin((rise * Math.PI) / 2) + (1 - plan.in_level) * climb];
}

/**
 * @param {HTMLElement} node
 * @param {string} text
 */
function write(node, text) {
  if (node.textContent !== text) node.textContent = text;
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  root.innerHTML =
    '<p class="caption"></p><span class="elapsed" aria-hidden="true"></span><span class="left" aria-hidden="true"></span>' +
    '<span class="badge" aria-hidden="true" hidden></span><p class="readouts"></p>';
  const [caption, elapsed, left, badge, line] = /** @type {HTMLElement[]} */ ([...root.children]);
  root.setAttribute("aria-label", t("visor.label"));
  const percent = new Intl.NumberFormat(document.documentElement.lang, {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  });
  /** @type {Wave | null} */
  let wave = null;
  /** @type {Wave | null} */
  let next = null;
  /** @type {Wave | null} */
  let gone = null;
  let onDeck = "";
  let queued = "";
  let overlapping = false;
  /** @type {Promise<unknown>} */
  let asking = Promise.resolve();
  let asked = false;
  let refused = false;
  let stalled = false;
  let again = 0;
  let mark = "";
  let base = 0;
  let since = 0;
  let running = false;
  let looping = false;
  /** @type {[number, number] | null} */
  let jumped = null;
  /** @type {EffectsPlan | null} */
  let bentBy = null;
  let toggled = false;
  let reread = false;
  let nudge = 0;
  /** @type {number | null} */
  let farSince = null;
  let followed = false;
  let read = mirror.meter;
  let heardAt = 0;
  /** @type {{id: number, x: number, from: number, to: number | null} | null} */
  let drag = null;
  let page = 0;
  let painted = "";
  let markup = "";
  let drawing = 0;

  const length = () => mirror.state.playback?.track?.duration ?? 0;
  /** @param {number} seconds */
  const within = (seconds) => Math.min(Math.max(seconds, 0), length());

  function position(moment = performance.now()) {
    const [from, at] = jumped ?? [base, since];
    const elapsed = running ? (moment - at) / 1000 : 0;
    const run = elapsed + nudge * Math.min(elapsed, NUDGE_S);
    const done = mirror.state.transition?.done;
    const u = done ? behind(done, from - done.start) : 0;
    let seconds = from + (done ? reach(done, u + run) - reach(done, u) : run);
    if (bentBy && seconds > bentBy.ramp_out_at) {
      const start = Math.max(from, bentBy.ramp_out_at);
      const spent = done ? behind(done, start - done.start) - u : start - from;
      const v = outputAt(bentBy, start);
      seconds = start + (outgoing(bentBy, v + run - spent) - outgoing(bentBy, v));
    }
    return looping && length() ? seconds % length() : Math.min(seconds, length() || Infinity);
  }

  const shown = () => drag?.to ?? position();

  /**
   * @param {number} seconds
   * @param {number} span
   * @returns {View}
   */
  function scene(seconds, span) {
    const coming = mirror.state.transition?.coming;
    const done = mirror.state.transition?.done;
    if (done) {
      const now = behind(done, seconds - done.start);
      const ends = untilCross(done) + done.fade_out;
      if (now - span / 2 < Math.max(done.held + done.ramp, ends + TURN_S)) {
        const secondOf = (/** @type {number} */ u) => (u < 0 ? 0 : done.start + reach(done, u));
        return { plan: done, now, out: gone, into: wave, handed: true, secondOf };
      }
    }
    if (coming && outputAt(coming, seconds) > -span) {
      const now = outputAt(coming, seconds);
      return { plan: coming, now, out: wave, into: next, handed: false, secondOf: (u) => outgoing(coming, u) };
    }
    return { plan: null, now: seconds, out: wave, into: wave, handed: false, secondOf: (u) => u };
  }

  let view = scene(0, 0);

  /** @param {EffectsPlan | null} plan */
  function label(plan) {
    let [text, hint] = ["", ""];
    if (plan?.beat) {
      const pct = (plan.speed - 1) * 100;
      const pitch = `${pct > 0 ? "+" : "-"}${percent.format(Math.abs(pct))}`;
      const pitched = Math.abs(pct) >= PITCHED_PCT;
      const [out, into] = [plan.grid_out, plan.grid_in].map((grid) => (grid ? Math.round(grid.bpm) : 0));
      text = t("visor.sync") + (pitched ? ` ${pitch}%` : "");
      hint = t(`visor.beat${out && into ? "_bpm" : ""}${pitched ? "_pitch" : ""}`, { out, in: into, pitch });
    } else if (plan) {
      [text, hint] = [t("visor.fade"), t(plan.reason ? `visor.reason.${plan.reason}` : "visor.volume")];
    }
    write(badge, text);
    badge.hidden = !text;
    badge.classList.toggle("fade", !plan?.beat);
    if (root.title !== hint) root.title = hint;
  }

  /**
   * The line of readouts under the screen: the time of each deck, A on the left and B on the right, the transition, and
   * the tempo of both decks, when one of them has one. And the caption on top of the screen: the kind of the transition
   * while the outgoing track still sounds or a plan is on, else the state of the deck on air.
   * @param {number} seconds
   */
  function readouts(seconds) {
    const { playback, queue, transition } = mirror.state;
    const track = playback?.track;
    const next = queue?.items[0];
    const { coming, done } = transition ?? {};
    const u = done ? behind(done, seconds - done.start) : 0;
    const gone = done && track && u <= untilCross(done) + done.fade_out ? queue?.history?.at(-1) : undefined;
    const air = {
      name: "air",
      time: track ? clock(seconds) : "-:--",
      bpm: coming?.grid_out?.bpm ?? done?.grid_in?.bpm ?? tempoOf(track),
    };
    const cued =
      gone && done
        ? {
            name: "next",
            time: clock(outgoing(done, Math.max(0, u))),
            bpm: done.grid_out?.bpm ?? tempoOf(gone),
          }
        : {
            name: "next",
            time: next ? "0:00" : "-:--",
            bpm: coming?.grid_in?.bpm ?? tempoOf(next),
          };
    const [a, b] = root.parentElement?.querySelector("#next_deck[data-left]") ? [cued, air] : [air, cued];
    const passage = coming
      ? t("mix.transition_in", { time: clock(coming.at - seconds) })
      : gone
        ? t("visor.crossing")
        : track && next && !playback?.repeat
          ? t("visor.ends_in", { time: clock(length() - seconds) })
          : track && playback?.repeat
            ? t("visor.repeating")
            : track
              ? t("visor.no_next")
              : "";
    const html =
      `<span class="${a.name}"><b>A</b>${a.time}</span><span class="${b.name}"><b>B</b>${b.time}</span>` +
      (passage && `<span>${passage}</span>`) +
      (a.bpm || b.bpm ? `<span>${t("visor.bpm", { a: bpmText(a.bpm), b: bpmText(b.bpm) })}</span>` : "");
    if (html !== markup) line.innerHTML = markup = html;
    const plan = gone ? done : coming;
    const status = playback?.error && playback.status !== "playing" ? "error" : playback?.status;
    write(caption, plan ? t(plan.beat ? "visor.beat" : "visor.by_volume") : t(`deck.status.${status}`));
  }

  /** @param {Brush} brush */
  function draw(brush) {
    const { cells, width, height } = brush;
    const { plan, now, out, into, handed } = view;
    const at = Math.floor(now / STEP_S);
    const rows = height % 2 ? height : height - 1;
    const axis = (rows - 1) / 2;
    if (!reducedMotion.matches) page = at - Math.floor(width / 2);
    else if (at < page + width * 0.05 || at > page + width * 0.9) page = at - Math.floor(width * 0.15);
    const edge = page * STEP_S;
    const ends = plan ? untilCross(plan) + plan.fade_out : 0;
    const turned = handed ? part((edge - ends) / TURN_S) : 0;
    const tint = reducedMotion.matches ? Math.ceil(turned) : Math.round(turned * TURNS) / TURNS;
    const entering = AMBER.map((color, band) => blend(CYAN[band], color, tint));
    const all = Array.from({ length: rows }, (_, y) => y);
    const [top, bottom] = [all.filter((y) => y < axis), all.filter((y) => y > axis)];

    /**
     * @param {number} u
     * @returns {[Side, Side]}
     */
    const sides = (u) => {
      if (!plan) {
        const whole = { shape: into, seconds: u, gain: 1, base: AMBER };
        return [whole, whole];
      }
      const [outGain, inGain] = gains(plan, u);
      const going = { shape: out, seconds: outgoing(plan, u), gain: outGain, base: AMBER };
      const coming = { shape: into, seconds: plan.start + reach(plan, u), gain: inGain, base: entering };
      return u < 0 ? [going, going] : u > ends ? [coming, coming] : [going, coming];
    };

    /**
     * @param {Side} side
     * @param {number} x
     * @param {boolean} played
     * @param {number} direction
     */
    const half = ({ shape, seconds, gain, base }, x, played, direction) => {
      const i = Math.floor(seconds / STEP_S + 1e-6);
      if (!shape || i < 0 || i >= shape.count) return 0;
      const colors = palette(base, gain)[played ? 1 : 0];
      const tall = (0.7 + 0.3 * gain) * axis;
      const [low, mid, high] = [0, 1, 2].map((band) => Math.round(shape.height[shape.bytes[3 * i + band]] * tall));
      for (let k = 1; k <= Math.max(low, mid, high); k++) {
        cells[(axis + direction * k) * width + x] = k <= high ? colors[2] : k <= mid ? colors[1] : colors[0];
      }
      return high ? colors[2] : mid ? colors[1] : low ? colors[0] : 0;
    };

    /**
     * @param {EffectsGrid | null} grid
     * @param {(second: number) => number} placed
     * @param {(u: number) => number[] | null} rowsAt
     * @param {Color} color
     */
    const beats = (grid, placed, rowsAt, color) => {
      if (!grid) return;
      for (let n = Math.ceil((grid.start - grid.phase) / grid.period); ; n++) {
        const second = grid.phase + n * grid.period;
        const u = placed(second);
        const x = Math.round(u / STEP_S) - page;
        if (second > grid.end || x >= width) return;
        if (x < 0) continue;
        for (const y of rowsAt(u) ?? []) dot(brush, x, y, rgb(...color, y === 0 || y === rows - 1 ? 255 : 77));
      }
    };

    cells.fill(BACKGROUND);
    for (let x = 0; x < width; x++) {
      const [up, down] = sides((page + x) * STEP_S);
      const played = page + x < at;
      if (up !== down) for (let y = axis + 1; y < rows; y++) cells[y * width + x] = BOTH;
      const above = half(up, x, played, -1);
      half(down, x, played, 1);
      cells[axis * width + x] = (up === down && above) || AXIS;
    }
    const slice = mirror.state.transition;
    if (plan?.beat) {
      const inBeat = blend(BEAT_IN, BEAT, tint);
      const back = (/** @type {number} */ second) => behind(plan, second - plan.start);
      beats(plan.grid_out, (second) => outputAt(plan, second), (u) => (u < 0 ? all : u <= ends ? top : null), BEAT);
      beats(plan.grid_in, back, (u) => (u < 0 ? null : u <= ends ? bottom : all), inBeat);
    } else if (!plan) {
      if (slice?.done?.beat) beats(slice.done.grid_in, (second) => second, () => all, BEAT);
      if (slice?.coming?.beat) beats(slice.coming.grid_out, (second) => second, () => all, BEAT);
    }
    const needle = at - page;
    for (let y = 0; y < rows; y++) dot(brush, needle, y, NEEDLE);
    for (const y of [0, rows - 1]) for (const x of [needle - 1, needle + 1]) dot(brush, x, y, NEEDLE);
    label(plan && ends >= edge && 0 <= edge + width * STEP_S ? plan : null);
  }

  function render() {
    const seconds = shown();
    const total = length();
    write(elapsed, clock(seconds));
    write(left, total ? `-${clock(Math.ceil(total - seconds))}` : clock(0));
    readouts(seconds);
    view = scene(seconds, Math.floor(root.clientWidth / CELL) * STEP_S);
    const key = `${Math.floor(view.now / STEP_S)} ${mirror.rev} ${wave?.count} ${next?.count}`;
    if (key === painted) return;
    painted = key;
    paint(root, draw);
  }

  function tick() {
    drawing = 0;
    if (mirror.meter !== read || farSince !== null) {
      read = mirror.meter;
      followMeter();
    }
    render();
    if (running && stalled && wave && wave.count * STEP_S - position() < NEAR_S) {
      stalled = false;
      again = setTimeout(ask, AGAIN_MS, onDeck, wave.count);
    }
    if (running) drawing = requestAnimationFrame(tick);
  }

  function wake() {
    if (!drawing) drawing = requestAnimationFrame(tick);
  }

  /** @param {string} ref */
  function waveform(ref) {
    const reply = asking.then(() => send("waveform", { ref }));
    asking = reply;
    return reply;
  }

  /**
   * @param {string} ref
   * @param {number} had
   */
  function ask(ref, had) {
    waveform(ref).then((reply) => {
      if (ref !== onDeck) return;
      if (!reply.ok) {
        if (!refused && !ref.startsWith("shelf:")) again = setTimeout(ask, AGAIN_MS, ref, had);
        refused = true;
        return;
      }
      const got = { ref, ...shaped(/** @type {{columns: string}} */ (reply.data).columns) };
      wave = got;
      wake();
      const short = got.count * STEP_S < (length() || Infinity) - WHOLE_S;
      if (got.count > had && short) again = setTimeout(ask, AGAIN_MS, ref, got.count);
      else stalled = short && !ref.startsWith("shelf:");
    });
  }

  /** @param {string} ref */
  function askNext(ref) {
    waveform(ref).then((reply) => {
      if (!reply.ok || ref !== queued) return;
      next = { ref, ...shaped(/** @type {{columns: string}} */ (reply.data).columns) };
      wake();
    });
  }

  /** @param {number} seconds */
  function jump(seconds) {
    [jumped, nudge, farSince] = [[seconds, performance.now()], 0, null];
    wake();
    send("seek", { seconds }).then((reply) => {
      if (reply.ok) return;
      jumped = null;
      notice(reply.error);
      wake();
    });
  }

  function sync() {
    const deck = mirror.state.playback;
    const ref = deck?.track?.ref ?? "";
    const anchored = `${deck?.starting} ${deck?.anchor?.frame} ${deck?.anchor?.seconds}`;
    const go = deck?.status === "playing" && !deck.starting;
    const repeat = Boolean(deck?.repeat);
    const turned = toggled || go !== running;
    if (anchored !== mark) {
      if (mark && !turned) [bentBy, reread] = [null, true];
      [mark, base, since, jumped, toggled] = [anchored, deck?.anchor?.seconds ?? 0, performance.now(), null, false];
      [nudge, farSince] = [0, null];
    } else if (go !== running || repeat !== looping) {
      [base, since, jumped, toggled, nudge] = [position(), performance.now(), null, turned, 0];
    }
    [running, looping] = [go, repeat];
    if (ref !== onDeck || repeat || !(go || deck?.status === "paused")) bentBy = null;
    const coming = mirror.state.transition?.coming;
    if (!coming) reread = false;
    if (coming && coming.speed_out !== 1 && !reread) bentBy = coming;
    const overlap = mirror.state.transition?.stage === "overlap";
    if (overlap && !overlapping) gone = wave;
    overlapping = overlap;
    if (ref !== onDeck) {
      clearTimeout(again);
      const kept = ref === next?.ref;
      wave = kept ? next : null;
      [onDeck, asked, refused, stalled] = [ref, kept, false, kept && !ref.startsWith("shelf:")];
    }
    if (ref && !asked && !deck?.starting) {
      asked = true;
      ask(ref, 0);
    }
    const first = (mirror.state.transition?.coming && mirror.state.queue?.items[0]?.ref) || "";
    if (first && first !== queued) {
      [queued, next] = [first, null];
      askNext(first);
    }
    wake();
  }

  function followMeter() {
    const heard = mirror.meter;
    if (!running || jumped || !heard || heard.frame < (mirror.state.playback?.anchor?.frame ?? 0)) return;
    const now = position(heardAt);
    const gap = heard.seconds - now;
    const near = Math.abs(gap) < LEAP_S;
    const coming = mirror.state.transition?.coming;
    const atHandover =
      followed &&
      coming &&
      now > Math.min(coming.at, length() || Infinity) - HANDOVER_S &&
      Math.abs(heard.seconds - coming.start) < HANDOVER_S;
    followed = true;
    farSince = near || !atHandover ? null : (farSince ?? performance.now());
    if (farSince !== null && performance.now() - farSince < LEAP_WAIT_MS) return;
    const pull = near && Math.abs(gap) >= STILL_S ? Math.min(Math.max(gap, -NUDGE), NUDGE) : 0;
    [base, since, nudge] = [near ? now : heard.seconds, heardAt, pull];
  }

  /** @param {PointerEvent} event */
  function drop(event) {
    if (drag?.id !== event.pointerId) return;
    const { to } = drag;
    drag = null;
    root.classList.remove("dragging");
    const column = Math.floor((event.clientX - root.getBoundingClientRect().left) / scale.factor / CELL);
    if (event.type === "pointerup") jump(to ?? within(view.secondOf((page + column) * STEP_S)));
    else wake();
  }

  root.addEventListener("pointerdown", (event) => {
    if (event.button || !length()) return;
    event.preventDefault();
    root.setPointerCapture(event.pointerId);
    drag = { id: event.pointerId, x: event.clientX, from: shown(), to: null };
    root.classList.add("dragging");
  });
  root.addEventListener("pointermove", (event) => {
    if (drag?.id !== event.pointerId) return;
    const moved = event.clientX - drag.x;
    if (drag.to === null && Math.abs(moved) <= DRAG_PX) return;
    drag.to = within(drag.from - (moved / scale.factor / CELL) * STEP_S);
    render();
  });
  root.addEventListener("pointerup", drop);
  root.addEventListener("pointercancel", drop);
  mirror.subscribe(sync);
  mirror.hear(() => {
    heardAt = performance.now();
  });
  sync();
  dress(root, mirror);
}
