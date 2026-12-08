/**
 * Drag a record from the shelf onto a deck on the two-deck desk, as in v0.7.0 (themes/ritmelli/shelf.js): dropping on
 * the deck on air plays it now; dropping on the next deck cues it next unless it is already next; dropping elsewhere or
 * pressing Esc returns the cover to the shelf.
 */

/** @import { LibraryRecord } from "../../contract.js" */
/** @import { Tools } from "../../main.js" */

const DRAG_PX = 6;
const RETURN_MS = 200;
const TWO_DECKS = "(min-width: 1400px) and (min-aspect-ratio: 20/19)";
const REDUCED = "(prefers-reduced-motion: reduce)";

/**
 * @typedef {{id: number, li: HTMLLIElement, cover: HTMLElement, record: LibraryRecord, x0: number, y0: number,
 *   x: number, y: number, dx: number, dy: number, target: HTMLElement | null, flying: HTMLDivElement | null}} Drag
 */

/**
 * @param {HTMLElement} root
 * @param {HTMLElement} records
 * @param {{record: (id: string) => LibraryRecord | undefined, play: (each: LibraryRecord) => void,
 *   playNext: (each: LibraryRecord) => void, mirror: Tools["mirror"], t: Tools["t"]}} actions
 */
export function dragToDeck(root, records, { record: find, play, playNext, mirror, t }) {
  if (!root.closest(".desk")) return;
  const twoDecks = matchMedia(TWO_DECKS);
  const reduced = matchMedia(REDUCED);
  /** @type {Drag | null} */
  let drag = null;
  /** @type {number | null} */
  let swallow = null;
  let suppressClick = false;
  let suppressTimer = 0;

  function suppress() {
    suppressClick = true;
    clearTimeout(suppressTimer);
    suppressTimer = setTimeout(() => { suppressClick = false; }, 0);
  }

  /**
   * @param {number} x
   * @param {number} y
   * @returns {{deck: HTMLElement, action: "now" | "next"} | null}
   */
  function targetAt(x, y) {
    const deck = document.elementFromPoint(x, y)?.closest(".desk #deck, .desk #next_deck");
    return deck instanceof HTMLElement ? { deck, action: deck.id === "next_deck" ? "next" : "now" } : null;
  }

  /**
   * @param {HTMLDivElement} flying
   * @param {Drag} active
   */
  function position(flying, active) {
    flying.style.transform = `translate(${active.x - active.dx}px, ${active.y - active.dy}px)`;
  }

  /**
   * @param {Drag} active
   * @param {{deck: HTMLElement, action: "now" | "next"} | null} found
   */
  function highlight(active, found) {
    const next = found?.deck ?? null;
    if (active.target && active.target !== next) delete active.target.dataset.dropTarget;
    if (found) found.deck.dataset.dropTarget = t(found.action === "now" ? "shelf.play_now" : "shelf.play_next");
    active.target = next;
  }

  function finish() {
    if (!drag) return;
    if (records.hasPointerCapture(drag.id)) records.releasePointerCapture(drag.id);
    if (drag.target) delete drag.target.dataset.dropTarget;
    drag.flying?.remove();
    drag.li.classList.remove("lifted");
    document.body.classList.remove("dragging-record");
    drag = null;
  }

  /** @param {Drag} active */
  function lift(active) {
    if (!active.li.isConnected) return finish();
    const box = active.cover.getBoundingClientRect();
    active.dx = active.x0 - box.left;
    active.dy = active.y0 - box.top;
    const flying = Object.assign(document.createElement("div"), { className: "flying-record" });
    flying.setAttribute("aria-hidden", "true");
    Object.assign(flying.style, { width: `${box.width}px`, height: `${box.height}px` });
    flying.append(active.cover.cloneNode(true));
    document.body.append(flying);
    active.flying = flying;
    position(flying, active);
    active.li.classList.add("lifted");
    document.body.classList.add("dragging-record");
    getSelection()?.removeAllRanges();
    try { records.setPointerCapture(active.id); } catch { /* pointer left */ }
  }

  /**
   * @param {Drag} active
   * @param {HTMLDivElement} flying
   */
  function returnBack(active, flying) {
    const { record } = active;
    active.flying = null;
    finish();
    const box = records.querySelector(`li[data-id="${CSS.escape(record.id)}"] .cover`)?.getBoundingClientRect();
    if (!box || reduced.matches) return flying.remove();
    flying.classList.add("returning");
    flying.style.transform = `translate(${box.left}px, ${box.top}px)`;
    setTimeout(() => flying.remove(), RETURN_MS);
  }

  /** @param {LibraryRecord} record */
  function sameNext(record) {
    const next = mirror.state.queue?.items[0];
    if (!next) return false;
    return next.ref === `shelf:${record.id}`
      || Boolean(record.youtube_id && (next.ref === `youtube:${record.youtube_id}` || next.video === record.youtube_id));
  }

  records.addEventListener("click", (event) => {
    if (!suppressClick) return;
    suppressClick = false;
    clearTimeout(suppressTimer);
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);

  records.addEventListener("pointerdown", (event) => {
    if (drag || !twoDecks.matches || event.pointerType !== "mouse" || event.button !== 0) return;
    const button = event.target instanceof Element ? event.target.closest(".play") : null;
    const li = button?.closest("li[data-id]");
    const cover = button?.querySelector(".cover");
    if (!(li instanceof HTMLLIElement) || !(cover instanceof HTMLElement)) return;
    const record = find(li.dataset.id ?? "");
    if (!record) return;
    drag = {
      id: event.pointerId, li, cover, record, x0: event.clientX, y0: event.clientY,
      x: event.clientX, y: event.clientY, dx: 0, dy: 0, target: null, flying: null,
    };
  });

  addEventListener("pointermove", (event) => {
    if (!drag || event.pointerId !== drag.id) return;
    drag.x = event.clientX;
    drag.y = event.clientY;
    if (!(event.buttons & 1)) return drag.flying ? returnBack(drag, drag.flying) : finish();
    if (!drag.flying) {
      if (Math.hypot(drag.x - drag.x0, drag.y - drag.y0) < DRAG_PX) return;
      lift(drag);
      if (!drag?.flying) return;
    }
    position(drag.flying, drag);
    highlight(drag, targetAt(drag.x, drag.y));
  });

  addEventListener("pointerup", (event) => {
    if (swallow === event.pointerId) { swallow = null; suppress(); return; }
    if (!drag || event.pointerId !== drag.id) return;
    if (!drag.flying) return finish();
    suppress();
    const found = targetAt(event.clientX, event.clientY);
    const { record } = drag;
    if (!found) return returnBack(drag, drag.flying);
    finish();
    if (found.action === "now") play(record);
    else if (!sameNext(record)) playNext(record);
  });

  addEventListener("pointercancel", (event) => {
    if (swallow === event.pointerId) swallow = null;
    if (!drag || event.pointerId !== drag.id) return;
    if (drag.flying) returnBack(drag, drag.flying);
    else finish();
  });

  document.addEventListener("keydown", (event) => {
    if (!drag?.flying || event.key !== "Escape") return;
    event.preventDefault();
    event.stopImmediatePropagation();
    swallow = drag.id;
    returnBack(drag, drag.flying);
  }, true);

  records.addEventListener("dragstart", (event) => {
    if (twoDecks.matches && event.target instanceof Element && event.target.closest(".play")) event.preventDefault();
  });

  twoDecks.addEventListener("change", () => { if (!twoDecks.matches) finish(); });
}
