import { pressUnderFinger } from "../press.js";

/** @import { Tools } from "../../main.js" */
/** @typedef {{src: string, cut: string}} Picture */

const ARROW = `<svg viewBox="0 0 5 3" width="10" height="6" shape-rendering="crispEdges" aria-hidden="true">
<path fill="currentColor" d="M0 0h5v1h-5zM1 1h3v1h-3zM2 2h1v1h-1z"/></svg>`;
const YOUTUBE_PICTURE = /^https:\/\/i\.ytimg\.com\/vi\/([^/]+)\//;
const SIZES = ["maxresdefault", "sddefault", "hqdefault", "mqdefault"];
const PLACEHOLDER_PX = 120;
const MEASURED_PX = 160;
const SAME_COLOR = 36;
const LEAST_ROWS = 0.04;
const LEAST_COLUMNS = 0.06;
const MOST_BANDS = 0.8;
/** @type {Map<string, Picture | Set<HTMLImageElement>>} */
const pictures = new Map();
/** @type {WeakMap<HTMLImageElement, {id: string, src: string}>} */
const originals = new WeakMap();

/**
 * The bands YouTube puts around the picture of a video, as an inset that cuts them: the rows, then the columns, of the
 * color of the middle of their edge. A band under 4% of the height, or a side band under 6% of the width, is no band,
 * and bands that would cut more than 80% stay.
 * @param {HTMLImageElement} picture
 */
function bands(picture) {
  const w = MEASURED_PX;
  const h = Math.round((w * picture.naturalHeight) / picture.naturalWidth);
  const canvas = Object.assign(document.createElement("canvas"), { width: w, height: h });
  const pen = /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d", { willReadFrequently: true }));
  pen.drawImage(picture, 0, 0, w, h);
  const { data } = pen.getImageData(0, 0, w, h);
  /** @type {(x: number, y: number) => number} */
  const at = (x, y) => (y * w + x) * 4;
  /** @type {(i: number, ref: number) => boolean} */
  const same = (i, ref) =>
    Math.abs(data[i] - data[ref]) + Math.abs(data[i + 1] - data[ref + 1]) + Math.abs(data[i + 2] - data[ref + 2]) <= SAME_COLOR;
  /** @type {(y: number, ref: number) => boolean} */
  const row = (y, ref) => {
    for (let x = 0; x < w; x += 2) if (!same(at(x, y), ref)) return false;
    return true;
  };
  let [top, bottom, left, right] = [0, 0, 0, 0];
  while (top < h / 2 && row(top, at(w >> 1, 0))) top++;
  while (bottom < h / 2 && row(h - 1 - bottom, at(w >> 1, h - 1))) bottom++;
  if (top < h * LEAST_ROWS) top = 0;
  if (bottom < h * LEAST_ROWS) bottom = 0;
  if (top + bottom > h * MOST_BANDS) top = bottom = 0;
  const middle = (top + h - bottom) >> 1;
  /** @type {(x: number, ref: number) => boolean} */
  const column = (x, ref) => {
    for (let y = top; y < h - bottom; y += 2) if (!same(at(x, y), ref)) return false;
    return true;
  };
  while (left < w / 2 && column(left, at(0, middle))) left++;
  while (right < w / 2 && column(w - 1 - right, at(w - 1, middle))) right++;
  if (left < w * LEAST_COLUMNS || right < w * LEAST_COLUMNS || left + right > w * MOST_BANDS) left = right = 0;
  /** @type {(n: number, of: number) => string} */
  const share = (n, of) => (n ? `${(((n + 1) / of) * 100).toFixed(2)}%` : "0");
  return top || bottom || left || right ? `inset(${share(top, h)} ${share(right, w)} ${share(bottom, h)} ${share(left, w)})` : "";
}

/**
 * @param {HTMLImageElement} img
 * @param {Picture} picture
 */
function shown(img, picture) {
  if (picture.src && img.src !== picture.src) {
    img.removeAttribute("src");
    Object.assign(img, { crossOrigin: "anonymous", src: picture.src });
  }
  img.style.setProperty("object-view-box", picture.cut);
}

/**
 * The cover of a record in the case is as wide as the record, where the 320 px picture of the queue blurs: it takes the
 * biggest picture YouTube has, loaded once a video, with CORS so its bands can be measured and cut.
 * @param {HTMLImageElement} img
 */
function whole(img) {
  const id = YOUTUBE_PICTURE.exec(img.src)?.[1];
  if (!id) return;
  if (!originals.has(img)) originals.set(img, { id, src: img.src });
  const known = pictures.get(id);
  if (known instanceof Set) {
    known.add(img);
    return;
  }
  if (known) return shown(img, known);
  const waiting = new Set([img]);
  pictures.set(id, waiting);
  /** @type {(sizes: string[]) => void} */
  const tried = ([size, ...rest]) => {
    const probe = Object.assign(new Image(), { crossOrigin: "anonymous", referrerPolicy: "no-referrer" });
    probe.onload = () => {
      if (probe.naturalWidth <= PLACEHOLDER_PX && rest.length) return tried(rest);
      const found = { src: probe.src, cut: bands(probe) };
      pictures.set(id, found);
      for (const each of waiting) if (each.isConnected) shown(each, found);
    };
    probe.onerror = () => (rest.length ? tried(rest) : pictures.set(id, { src: "", cut: "" }));
    probe.src = `https://i.ytimg.com/vi/${id}/${size}.jpg`;
  };
  tried(SIZES);
}

/**
 * Undoes whole() on a cover when its queue leaves both the record case and the two-deck desk: drops it from any pending
 * probe, clears the inline crop, and restores its original thumbnail without CORS.
 * @param {HTMLImageElement} img
 */
function restore(img) {
  const original = originals.get(img);
  if (!original) return;
  const known = pictures.get(original.id);
  if (known instanceof Set) known.delete(img);
  img.style.removeProperty("object-view-box");
  if (img.src !== original.src) {
    img.removeAttribute("src");
    Object.assign(img, { crossOrigin: null, src: original.src });
  }
}

/**
 * Puts the queue in the record case of v0.7.0 while `when` matches (always when omitted, as on the phone; under 900 px
 * on the desk): shut, it shows the next record, and its key opens and shuts it; the list of a shut case takes no touch
 * and no focus. Each record knows its place, so it stands against the wall of the box. Covers take the full,
 * band-cropped YouTube picture while the case is active or `alsoCovers` matches (the two-deck desk), and return to
 * their original thumbnail when neither matches.
 * @param {HTMLElement} root
 * @param {Pick<Tools, "t">} tools
 * @param {MediaQueryList} [when]
 * @param {MediaQueryList} [alsoCovers]
 */
export function encase(root, { t }, when, alsoCovers) {
  const sheet = Object.assign(document.createElement("link"), { rel: "stylesheet" });
  sheet.href = new URL("case.css", import.meta.url).href;
  document.head.append(sheet);
  const header = /** @type {HTMLElement} */ (root.querySelector("header"));
  const clear = /** @type {HTMLElement} */ (header.querySelector(".clear"));
  const list = /** @type {HTMLOListElement} */ (root.querySelector("ol"));
  const autoplay = root.querySelector(".autoplay");
  const box = Object.assign(document.createElement("div"), { className: "case" });
  const lid = Object.assign(document.createElement("button"), { type: "button", className: "lid", innerHTML: ARROW });
  const front = Object.assign(document.createElement("span"), { className: "front" });
  front.setAttribute("aria-hidden", "true");
  header.append(lid);
  header.before(box);
  box.append(header, list, front);
  box.style.setProperty("--next", JSON.stringify(t("queue.next")));
  const cased = () => !when || when.matches;
  const full = () => cased() || Boolean(alsoCovers?.matches);
  let open = false;
  const show = (/** @type {boolean} */ on) => {
    open = on;
    box.classList.toggle("open", on);
    lid.setAttribute("aria-expanded", String(on));
    lid.title = t(on ? "queue.close_list" : "queue.open_list");
    lid.setAttribute("aria-label", lid.title);
    list.inert = cased() && !on;
  };
  const place = () => {
    box.style.setProperty("--n", String(list.children.length));
    list.querySelectorAll("li").forEach((li, at) => li.style.setProperty("--i", String(at)));
  };
  const placed = () => {
    if (cased()) {
      place();
      if (!list.children.length && box.contains(document.activeElement) && autoplay instanceof HTMLElement) autoplay.focus();
    }
    list.querySelectorAll("img").forEach(whole);
  };
  const watch = new MutationObserver(placed);
  const syncCovers = () => {
    if (full()) {
      watch.observe(list, { childList: true });
      list.querySelectorAll("img").forEach(whole);
    } else {
      watch.disconnect();
      list.querySelectorAll("img").forEach(restore);
    }
  };
  const sync = () => {
    const on = cased();
    root.toggleAttribute("data-cased", on);
    lid.hidden = front.hidden = !on;
    clear.textContent = t(on ? "queue.clear_short" : "queue.clear");
    if (on) {
      clear.title = t("queue.clear");
      clear.setAttribute("aria-label", clear.title);
      place();
    } else {
      clear.removeAttribute("title");
      clear.removeAttribute("aria-label");
    }
    show(open);
    syncCovers();
  };
  lid.addEventListener("click", () => show(!open));
  pressUnderFinger(root, ".lid");
  sync();
  when?.addEventListener("change", sync);
  alsoCovers?.addEventListener("change", syncCovers);
}
