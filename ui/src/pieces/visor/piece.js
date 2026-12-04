import { notice } from "../../notice.js";
import { CELL, dot, paint, rgb } from "../../pixel/engine.js";
import { dress } from "../../pixel/sheets/visor.js";

/** @import { Tools } from "../../main.js" */
/** @import { Brush } from "../../pixel/engine.js" */

const STEP_S = 1 / 30;
const WHOLE_S = 1;
const AGAIN_MS = 2000;
const NEAR_S = 10;
const DRAG_PX = 3;
const LOUD_SHARE = 0.05;
const BACKGROUND = rgb(11, 8, 7);
const AXIS = rgb(46, 34, 25);
const NEEDLE = rgb(255, 246, 228);
const AHEAD = [rgb(168, 84, 22), rgb(243, 167, 60), rgb(255, 228, 170)];
const PLAYED = [rgb(97, 50, 15), rgb(127, 88, 34), rgb(178, 122, 45)];
const AMPLITUDE = Float32Array.from({ length: 256 }, (_, byte) => (byte ? 10 ** (byte / 85 - 3) : 0));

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
export function mount(root, { send, mirror }) {
  root.setAttribute("aria-hidden", "true");
  root.innerHTML = '<span class="elapsed"></span><span class="left"></span>';
  const [elapsed, left] = /** @type {HTMLElement[]} */ ([...root.children]);
  /** @type {ReturnType<typeof shaped> & {ref: string} | null} */
  let wave = null;
  let onDeck = "";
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
  /** @type {{id: number, x: number, from: number, to: number | null} | null} */
  let drag = null;
  let page = 0;
  let painted = "";
  let drawing = 0;

  const length = () => mirror.state.playback?.track?.duration ?? 0;
  /** @param {number} seconds */
  const within = (seconds) => Math.min(Math.max(seconds, 0), length());

  function position() {
    const [from, at] = jumped ?? [base, since];
    const seconds = from + (running ? (performance.now() - at) / 1000 : 0);
    return looping && length() ? seconds % length() : Math.min(seconds, length() || Infinity);
  }

  const shown = () => drag?.to ?? position();

  /** @param {Brush} brush */
  function draw(brush) {
    const { cells, width, height } = brush;
    const shape = wave;
    const at = Math.floor(shown() / STEP_S);
    const rows = height % 2 ? height : height - 1;
    const axis = (rows - 1) / 2;
    if (!reducedMotion.matches) page = at - Math.floor(width / 2);
    else if (at < page + width * 0.05 || at > page + width * 0.9) page = at - Math.floor(width * 0.15);
    cells.fill(BACKGROUND);
    for (let x = 0; x < width; x++) {
      const i = page + x;
      let inner = AXIS;
      if (shape && i >= 0 && i < shape.count) {
        const colors = i < at ? PLAYED : AHEAD;
        const [low, mid, high] = [0, 1, 2].map((band) => Math.round(shape.height[shape.bytes[3 * i + band]] * axis));
        for (let k = 1; k <= Math.max(low, mid, high); k++) {
          cells[(axis - k) * width + x] = cells[(axis + k) * width + x] =
            k <= high ? colors[2] : k <= mid ? colors[1] : colors[0];
        }
        inner = high ? colors[2] : mid ? colors[1] : low ? colors[0] : AXIS;
      }
      cells[axis * width + x] = inner;
    }
    const needle = at - page;
    for (let y = 0; y < rows; y++) dot(brush, needle, y, NEEDLE);
    for (const y of [0, rows - 1]) for (const x of [needle - 1, needle + 1]) dot(brush, x, y, NEEDLE);
  }

  function render() {
    const seconds = shown();
    const total = length();
    write(elapsed, clock(seconds));
    write(left, total ? `-${clock(Math.ceil(total - seconds))}` : clock(0));
    const key = `${Math.floor(seconds / STEP_S)} ${wave?.ref} ${wave?.count}`;
    if (key === painted) return;
    painted = key;
    paint(root, draw);
  }

  function tick() {
    drawing = 0;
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

  /**
   * @param {string} ref
   * @param {number} had
   */
  function ask(ref, had) {
    send("waveform", { ref }).then((reply) => {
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

  /** @param {number} seconds */
  function jump(seconds) {
    jumped = [seconds, performance.now()];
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
    const anchored = `${ref} ${deck?.anchor?.frame} ${deck?.anchor?.seconds}`;
    const go = deck?.status === "playing" && !deck.starting;
    const repeat = Boolean(deck?.repeat);
    if (anchored !== mark) [mark, base, since, jumped] = [anchored, deck?.anchor?.seconds ?? 0, performance.now(), null];
    else if (go !== running || repeat !== looping) [base, since, jumped] = [position(), performance.now(), null];
    [running, looping] = [go, repeat];
    if (ref !== onDeck) {
      clearTimeout(again);
      [onDeck, wave, asked, refused, stalled] = [ref, null, false, false, false];
    }
    if (ref && !asked && !deck?.starting) {
      asked = true;
      ask(ref, 0);
    }
    wake();
  }

  /** @param {PointerEvent} event */
  function drop(event) {
    if (drag?.id !== event.pointerId) return;
    const { to } = drag;
    drag = null;
    root.classList.remove("dragging");
    const column = Math.floor((event.clientX - root.getBoundingClientRect().left) / CELL);
    if (event.type === "pointerup") jump(to ?? within((page + column) * STEP_S));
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
    drag.to = within(drag.from - (moved / CELL) * STEP_S);
    render();
  });
  root.addEventListener("pointerup", drop);
  root.addEventListener("pointercancel", drop);
  mirror.subscribe(sync);
  sync();
  dress(root, mirror);
}
