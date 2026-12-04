import { notice } from "../../notice.js";
import { paintSave, saveArgs, saveButton, saveLook, videoOf } from "../save/button.js";

/** @import { QueueEntry, State } from "../../contract.js" */
/** @import { Tools } from "../../main.js" */
/** @import { Reply } from "../../send.js" */

const COLORS = [
  ["#F3A73C", "#2A1812"],
  ["#23382E", "#EEE3CF"],
  ["#5E1C25", "#EEE3CF"],
  ["#CFC7B8", "#2A1812"],
  ["#1E4A52", "#EEE3CF"],
];
const DRAWN_CROSS_PX = 10;
const CROSS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg>';
const GRIP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 9h14M5 15h14"/></svg>';
const SKELETON = `<header><h2></h2><button type="button" class="clear"></button></header><ol></ol>
<p class="empty"></p><button type="button" class="autoplay" role="switch"></button>
<dialog><form method="dialog"><p></p><button value="no"></button><button value="yes"></button></form></dialog>`;
const WORDS = [
  ["h2", "queue.title"],
  [".clear", "queue.clear"],
  [".empty", "queue.no_entries"],
  [".autoplay", "queue.autoplay"],
  ["dialog p", "queue.clear_asked"],
  ["[value=no]", "queue.cancel"],
  ["[value=yes]", "queue.clear"],
];

/** @param {string} text */
function hashed(text) {
  let hash = 2166136261;
  for (const sign of text) hash = Math.imul(hash ^ (sign.codePointAt(0) ?? 0), 16777619);
  return hash >>> 0;
}

/** @param {number} seconds */
function clock(seconds) {
  const whole = Math.max(0, Math.floor(seconds));
  const two = (/** @type {number} */ part) => String(part).padStart(2, "0");
  const [hours, minutes, rest] = [Math.floor(whole / 3600), Math.floor((whole % 3600) / 60), whole % 60];
  return hours ? `${hours}:${two(minutes)}:${two(rest)}` : `${minutes}:${two(rest)}`;
}

/** @param {QueueEntry} entry */
function cover(entry) {
  const box = Object.assign(document.createElement("span"), { className: "cover" });
  const lettered = () => {
    const [back, front] = COLORS[hashed(entry.ref.slice(entry.ref.indexOf(":") + 1)) % COLORS.length];
    Object.assign(box.style, { background: back, color: front });
    box.textContent = entry.title.trim().charAt(0).toUpperCase();
  };
  if (!entry.thumb) {
    lettered();
    return box;
  }
  const image = Object.assign(new Image(), { alt: "", decoding: "async", referrerPolicy: "no-referrer" });
  image.addEventListener("error", lettered, { once: true });
  image.src = entry.thumb;
  box.append(image);
  return box;
}

/**
 * @param {string} className
 * @param {string} label
 * @param {string} icon
 */
function button(className, label, icon) {
  const made = Object.assign(document.createElement("button"), { type: "button", className, innerHTML: icon });
  made.setAttribute("aria-label", label);
  return made;
}

/**
 * @param {string} className
 * @param {string} text
 */
function line(className, text) {
  return Object.assign(document.createElement("span"), { className, textContent: text });
}

/**
 * @param {QueueEntry} entry
 * @param {Tools["t"]} t
 */
function row(entry, t) {
  const { title } = entry;
  const li = Object.assign(document.createElement("li"), { className: entry.similar ? "similar" : "" });
  li.dataset.qid = entry.qid;
  const usual = [entry.similar && t("queue.similar"), entry.channel, entry.duration !== null && clock(entry.duration)];
  const [about, video] = [line("about", ""), videoOf(entry.ref)];
  const save = saveButton(video, title);
  const play = button("play", t("queue.play", { title }), "");
  play.append(cover(entry), line("title", title), about);
  li.append(play, save, button("remove", t("queue.remove", { title }), CROSS), button("handle", t("queue.move", { title }), GRIP));
  /** @param {State} state */
  const paint = (state) => {
    const { look, percent } = saveLook(state, video);
    save.hidden = !video || look === "saved";
    if (!save.hidden) paintSave(save, state, t);
    const text = look === "downloading" ? t("queue.downloading", { percent })
      : look === "retry" ? t("queue.not_downloaded") : usual.filter(Boolean).join(" · ");
    if (about.textContent !== text) about.textContent = text;
  };
  return { li, paint };
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  const sheet = Object.assign(document.createElement("link"), { rel: "stylesheet" });
  sheet.href = new URL("piece.css", import.meta.url).href;
  document.head.append(sheet);
  root.innerHTML = SKELETON;
  const found = (/** @type {string} */ selector) => /** @type {HTMLElement} */ (root.querySelector(selector));
  for (const [selector, key] of WORDS) found(selector).textContent = t(key);
  const [list, clear, empty, autoplay] = [found("ol"), found(".clear"), found(".empty"), found(".autoplay")];
  const asked = /** @type {HTMLDialogElement} */ (found("dialog"));
  let last = "";
  let dragging = false;
  let rows = /** @type {ReturnType<typeof row>[]} */ ([]);
  let touched = /** @type {PointerEvent | null} */ (null);
  window.addEventListener("pointerdown", (event) => {
    touched = event.pointerType === "touch" ? event : null;
  }, true);

  const draw = () => {
    const items = mirror.state.queue?.items ?? [];
    const on = mirror.state.autoplay?.on;
    autoplay.hidden = on === undefined;
    autoplay.setAttribute("aria-checked", String(Boolean(on)));
    clear.hidden = !items.length;
    empty.hidden = items.length > 0 || mirror.rev < 0;
    const seen = JSON.stringify(items);
    const built = seen !== last && !dragging;
    if (built) rows = items.map((entry) => row(entry, t));
    for (const { paint } of rows) paint(mirror.state);
    if (!built) return;
    last = seen;
    const focused = document.activeElement;
    const held = focused && list.contains(focused) && focused.closest("li");
    const kept = held ? `[data-qid="${held.dataset.qid}"] .${focused.classList[0]}` : "";
    list.replaceChildren(...rows.map(({ li }) => li));
    const again = kept && list.querySelector(kept);
    if (again instanceof HTMLElement) again.focus();
  };
  const redraw = () => {
    last = "";
    draw();
  };
  const told = async (/** @type {Promise<Reply>} */ sent) => {
    const reply = await sent.catch(() => null);
    if (reply && !reply.ok) notice(reply.error);
    return Boolean(reply?.ok);
  };
  const onCross = (/** @type {Element} */ pressed) => {
    const { left, top, width, height } = pressed.getBoundingClientRect();
    const near = (/** @type {number} */ off) => Math.abs(off) <= DRAWN_CROSS_PX / 2;
    return !touched || (near(touched.clientX - left - width / 2) && near(touched.clientY - top - height / 2));
  };
  const move = async (/** @type {HTMLElement} */ li, /** @type {number} */ to) => {
    if (!(await told(send("move", { qid: String(li.dataset.qid), to })))) redraw();
  };

  list.addEventListener("click", (event) => {
    const pressed = event.target instanceof Element ? event.target.closest("button") : null;
    const qid = pressed?.closest("li")?.dataset.qid;
    if (!pressed || !qid) return;
    if (pressed.classList.contains("play")) told(send("play_queued", { qid }));
    if (pressed.classList.contains("remove") && (!event.detail || onCross(pressed))) told(send("remove", { qid }));
    if (pressed.classList.contains("save")) told(send("save", saveArgs(pressed)));
  });
  list.addEventListener("keydown", (event) => {
    const step = event.key === "ArrowUp" ? -1 : event.key === "ArrowDown" ? 1 : 0;
    const li = event.target instanceof Element && event.target.matches(".handle") ? event.target.closest("li") : null;
    if (!step || !li) return;
    event.preventDefault();
    const to = [...list.children].indexOf(li) + step;
    if (to >= 0 && to < list.children.length) move(li, to);
  });
  list.addEventListener("pointerdown", (event) => {
    const handle = event.target instanceof Element ? event.target.closest(".handle") : null;
    const li = handle?.closest("li");
    if (!(handle instanceof HTMLElement) || !li || event.button > 0) return;
    const from = [...list.children].indexOf(li);
    const done = new AbortController();
    let start = event.clientY;
    handle.setPointerCapture(event.pointerId);
    dragging = true;
    li.classList.add("dragged");
    handle.addEventListener("pointermove", (moving) => {
      let dy = moving.clientY - start;
      const { previousElementSibling: before, nextElementSibling: after } = li;
      if (before instanceof HTMLElement && dy < -before.offsetHeight / 2) {
        li.after(before);
        start -= before.offsetHeight;
        dy += before.offsetHeight;
      } else if (after instanceof HTMLElement && dy > after.offsetHeight / 2) {
        li.before(after);
        start += after.offsetHeight;
        dy -= after.offsetHeight;
      }
      li.style.transform = `translateY(${dy}px)`;
    }, { signal: done.signal });
    const dropped = () => {
      done.abort();
      dragging = false;
      li.style.transform = "";
      li.classList.remove("dragged");
      const to = [...list.children].indexOf(li);
      if (to === from) redraw();
      else move(li, to);
    };
    handle.addEventListener("pointerup", dropped, { signal: done.signal });
    handle.addEventListener("pointercancel", dropped, { signal: done.signal });
  });
  clear.addEventListener("click", () => {
    asked.returnValue = "";
    asked.showModal();
  });
  asked.addEventListener("close", () => {
    if (asked.returnValue === "yes") told(send("clear", {}));
  });
  autoplay.addEventListener("click", () => {
    told(send("autoplay", { on: !mirror.state.autoplay?.on }));
  });
  mirror.subscribe(draw);
  draw();
}
