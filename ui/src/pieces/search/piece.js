import { notice } from "../../notice.js";
import { said } from "../../texts.js";

/** @import { Tools } from "../../main.js" */
/** @import { Reply } from "../../send.js" */
/**
 * @typedef {{ref: string, title: string, duration: number | null, channel: string | null, thumb: string | null}} Hit
 */
/**
 * @typedef {{text: string, link: string | null, hits: readonly Hit[], busy: boolean, failed: string, asked: number,
 *   dry: number, more: boolean, stuck: boolean, end: boolean}} Looked
 */

const PAUSE_MS = 600;
const FEWEST = 3;
const PAGE = 20;
const LAST = 200;
const DRY = 2;
const PASTED = /^https?:\/\/|youtu\.be\/|youtube\.com\//i;
const LINK = /(?:v=|youtu\.be\/|shorts\/|embed\/)([A-Za-z0-9_-]{11})/;
const TOUCH = matchMedia("(pointer: coarse)");
const STROKE = 'fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"';
const SAVE = `<svg viewBox="0 0 24 24" ${STROKE} aria-hidden="true">
<circle cx="12" cy="12" r="8.6"/><path d="M12 8v8M8 12h8"/></svg>`;
const SAVED = `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.6" fill="currentColor"/>
<path d="M7.8 12.3l2.8 2.8 5.6-5.8" fill="none" stroke="#2A1812" stroke-width="2.2" stroke-linecap="round"/></svg>`;
const QUEUE = `<svg viewBox="0 0 24 24" ${STROKE} aria-hidden="true">
<path d="M4 6.5h12M4 11.5h12M4 16.5h7M17.5 13.5v7M14 17h7"/></svg>`;
const PLACE = `<form role="search"><button class="back" type="button" hidden>
<svg viewBox="0 0 24 24" ${STROKE} aria-hidden="true"><path d="M19.5 12h-15M11 5.5L4.5 12l6.5 6.5"/></svg></button>
<input type="search" autocomplete="off" enterkeyhint="search" spellcheck="false"></form>
<div class="found" hidden><h2></h2><p class="status" role="status"></p><p class="error" role="alert"></p>
<div class="roll"><ul></ul><p class="more" aria-live="polite"></p></div></div>`;

/** @param {number} seconds */
function clock(seconds) {
  const whole = Math.floor(seconds);
  const two = (/** @type {number} */ part) => String(part).padStart(2, "0");
  const [hours, minutes, rest] = [Math.floor(whole / 3600), Math.floor(whole / 60) % 60, whole % 60];
  return hours ? `${hours}:${two(minutes)}:${two(rest)}` : `${minutes}:${two(rest)}`;
}

/**
 * @param {string} tag
 * @param {string} name
 * @param {string} [text]
 */
function made(tag, name, text = "") {
  return Object.assign(document.createElement(tag), { className: name, textContent: text });
}

/** @param {Reply} reply */
function told(reply) {
  if (!reply.ok) notice(reply.error);
}

/**
 * @param {string} link
 * @returns {Hit}
 */
function pasted(link) {
  const video = LINK.exec(link)?.[1] ?? link;
  return { ref: `youtube:${video}`, title: link, duration: null, channel: null, thumb: null };
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  const style = new URL("piece.css", import.meta.url).href;
  document.head.append(Object.assign(document.createElement("link"), { rel: "stylesheet", href: style }));
  root.innerHTML = PLACE;
  const pick = (/** @type {string} */ selector) => /** @type {HTMLElement} */ (root.querySelector(selector));
  const input = /** @type {HTMLInputElement} */ (pick("input"));
  const [found, heading, status, error, list, tail] = [".found", "h2", ".status", ".error", "ul", ".more"].map(pick);
  const [roll, back] = [".roll", ".back"].map(pick);
  const watcher = new IntersectionObserver(
    (seen) => {
      if (seen.some((each) => each.isIntersecting)) next();
    },
    { rootMargin: "0px 0px 600px 0px" },
  );
  /** @type {Looked | null} */
  let looked = null;
  /** @type {readonly Hit[]} */
  let drawn = [];
  let timer = 0;

  /**
   * @param {string} text
   * @param {number} start
   * @returns {Promise<readonly Hit[] | string>}
   */
  async function ask(text, start) {
    try {
      const reply = await send("search", { text, count: PAGE, start });
      return reply.ok ? /** @type {{hits: Hit[]}} */ (reply.data).hits : said(reply.error);
    } catch {
      return `${t("search.error.offline")} ${t("search.error.offlineHint")}`;
    }
  }

  /** @param {string} text */
  function fresh(text) {
    return !looked || Boolean(looked.link) || looked.text !== text || Boolean(looked.failed);
  }

  /** @param {string} text */
  async function look(text) {
    const link = PASTED.test(text) ? text : null;
    const hits = link ? [pasted(link)] : looked && !looked.link ? looked.hits : [];
    /** @type {Looked} */
    const now = {
      text, link, hits, busy: !link, failed: "", asked: PAGE, dry: 0, more: false, stuck: false, end: false,
    };
    looked = now;
    roll.scrollTop = 0;
    draw();
    if (link) return;
    const first = await ask(text, 0);
    if (looked !== now) return;
    now.busy = false;
    if (typeof first === "string") now.failed = first;
    else Object.assign(now, { hits: first, end: !first.length });
    draw();
    again();
  }

  async function next() {
    const now = looked;
    if (!now || now.link || now.busy || now.more || now.end || now.failed) return;
    Object.assign(now, { more: true, stuck: false });
    draw();
    const page = await ask(now.text, now.asked);
    if (looked !== now) return;
    Object.assign(now, { more: false, stuck: typeof page === "string" });
    if (typeof page !== "string") {
      const seen = new Set(now.hits.map((hit) => hit.ref));
      const added = page.filter((hit) => !seen.has(hit.ref));
      now.asked += PAGE;
      now.dry = added.length ? 0 : now.dry + 1;
      now.hits = added.length ? [...now.hits, ...added] : now.hits;
      now.end = !page.length || now.dry >= DRY || now.asked >= LAST;
    }
    draw();
    if (!now.stuck) again();
  }

  function again() {
    watcher.disconnect();
    watcher.observe(tail);
  }

  function close() {
    clearTimeout(timer);
    input.value = "";
    looked = null;
    draw();
  }

  function draw() {
    found.hidden = back.hidden = !looked;
    if (!looked) return;
    const { text, link, hits, busy, failed, more, stuck, end } = looked;
    heading.title = heading.textContent = link ? t("search.pastedLink") : t("search.resultsFor", { query: text });
    const empty = failed || hits.length ? "" : t("search.noResults");
    status.textContent = busy ? t("search.searching") : link ? t("search.linkHint") : empty;
    error.textContent = failed;
    const over = end && hits.length ? t("search.end") : "";
    tail.textContent = more ? t("search.loadingMore") : stuck ? t("search.moreFailed") : over;
    if (hits !== drawn) {
      const grown = drawn.length > 0 && drawn.every((hit, at) => hits[at] === hit);
      const rows = hits.slice(grown ? drawn.length : 0).map((hit) => row(hit, link));
      if (grown) list.append(...rows);
      else list.replaceChildren(...rows);
      drawn = hits;
    }
    mark();
  }

  function mark() {
    const shelf = mirror.state.library?.shelf ?? [];
    for (const save of /** @type {NodeListOf<HTMLButtonElement>} */ (list.querySelectorAll(".save"))) {
      const kept = shelf.some((record) => record.youtube_id === save.dataset.video);
      if (save.dataset.kept === String(kept)) continue;
      save.dataset.kept = String(kept);
      save.disabled = kept;
      save.classList.toggle("saved", kept);
      save.innerHTML = kept ? SAVED : SAVE;
      const label = kept ? "search.result.saved" : "search.result.save";
      save.setAttribute("aria-label", t(label, { title: save.dataset.title ?? "" }));
    }
  }

  /**
   * @param {Hit} hit
   * @param {string | null} link
   */
  function row(hit, link) {
    const { ref, title, channel, thumb, duration } = hit;
    const video = ref.startsWith("youtube:") ? ref.slice("youtube:".length) : "";
    const li = document.createElement("li");
    const line = made(video ? "button" : "div", "line");
    const cover = made("span", "cover");
    if (thumb) cover.append(Object.assign(document.createElement("img"), { src: thumb, alt: "", loading: "lazy" }));
    const from = link ? t("search.pastedLink") : (channel ?? t("search.result.noChannel"));
    const words = made("span", "words");
    words.append(made("span", "title", title), made("span", "sub", duration ? `${from} · ${clock(duration)}` : from));
    line.append(cover, words);
    li.append(line);
    if (!video) return li;
    const about = link ? { url: link } : { youtube_id: video, title, channel, thumb, duration };
    const kept = link ? { url: link } : { youtube_id: video, title };
    const save = made("button", "save");
    Object.assign(save.dataset, { video, title });
    const queue = made("button", "queue");
    queue.innerHTML = QUEUE;
    line.setAttribute("aria-label", t("search.result.play", { title }));
    queue.setAttribute("aria-label", t("search.result.queue", { title }));
    line.addEventListener("click", () => send("play_now", about).then(told));
    save.addEventListener("click", () => send("save", kept).then(told));
    queue.addEventListener("click", () => send("enqueue", about).then(told));
    li.append(save, queue);
    return li;
  }

  input.placeholder = t(mirror.role === "phone" ? "search.promptShort" : "search.prompt");
  input.setAttribute("aria-label", t("search.prompt"));
  back.setAttribute("aria-label", t("search.backToShelf"));
  input.addEventListener("input", () => {
    clearTimeout(timer);
    const text = input.value.trim();
    if (PASTED.test(text)) look(text);
    else if (text.length >= FEWEST) {
      timer = setTimeout(() => {
        if (fresh(text)) look(text);
      }, PAUSE_MS);
    }
  });
  pick("form").addEventListener("submit", (event) => {
    event.preventDefault();
    clearTimeout(timer);
    const text = input.value.trim();
    if (TOUCH.matches) input.blur();
    if (!text) input.focus();
    else if (fresh(text)) look(text);
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Escape") close();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !looked || root.inert || document.querySelector("dialog[open], :popover-open")) return;
    event.preventDefault();
    event.stopPropagation();
    const inside = root.contains(document.activeElement);
    close();
    if (inside) input.focus();
  }, true);
  back.addEventListener("click", close);
  mirror.subscribe(mark);
}
