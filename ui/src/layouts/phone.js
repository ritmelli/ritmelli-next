import { mount as bar } from "../pieces/bar/piece.js";

/** @import { Tools } from "../main.js" */

const PAGE = ["search", "shelf", "queue"];
const STAGE = ["deck", "mix", "effects"];
const SURE_PX = 6;
const PULL_PX = 160;
const PULL_SHARE = 0.22;
const FLICK_PX = 40;
const FLICK_PX_PER_MS = 0.5;
const LOAD = performance.timeOrigin;
const DOWN = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"
stroke-linejoin="round" aria-hidden="true"><path d="M5.5 9l6.5 6.5L18.5 9"/></svg>`;

const sheet = Object.assign(document.createElement("link"), {
  rel: "stylesheet",
  href: new URL("phone.css", import.meta.url).href,
});
document.head.append(sheet);
await new Promise((done) => {
  sheet.onload = sheet.onerror = done;
});

/** @param {string} id */
function place(id) {
  return Object.assign(document.createElement("section"), { id });
}

/**
 * @param {HTMLElement} stage
 * @param {() => void} shut
 */
function pulled(stage, shut) {
  /** @type {{id: number, x: number, y: number, last: number, at: number, speed: number} | null} */
  let pull = null;
  const settle = () => {
    pull = null;
    stage.removeAttribute("data-pulling");
    stage.style.transform = "";
  };
  stage.addEventListener("pointerdown", (event) => {
    const from = /** @type {Element} */ (event.target);
    if (event.pointerType !== "touch" || stage.scrollTop > 0 || from.closest("input[type=range]")) return;
    pull = { id: event.pointerId, x: event.clientX, y: event.clientY, last: event.clientY, at: event.timeStamp, speed: 0 };
  });
  stage.addEventListener("pointermove", (event) => {
    if (!pull || event.pointerId !== pull.id) return;
    const down = event.clientY - pull.y;
    const aside = Math.abs(event.clientX - pull.x);
    if (!stage.hasAttribute("data-pulling")) {
      if (Math.hypot(down, aside) < SURE_PX) return;
      if (down <= aside) return settle();
      stage.toggleAttribute("data-pulling", true);
    }
    if (event.timeStamp > pull.at) pull.speed = (event.clientY - pull.last) / (event.timeStamp - pull.at);
    pull.last = event.clientY;
    pull.at = event.timeStamp;
    stage.style.transform = `translateY(${Math.max(0, down)}px)`;
  });
  stage.addEventListener("pointerup", (event) => {
    if (!pull || event.pointerId !== pull.id) return;
    const down = event.clientY - pull.y;
    const far = down > Math.min(PULL_PX, innerHeight * PULL_SHARE) || (down > FLICK_PX && pull.speed > FLICK_PX_PER_MS);
    settle();
    if (far) shut();
  });
  stage.addEventListener("pointercancel", settle);
  /** @param {TouchEvent} event */
  const swallow = (event) => {
    if (stage.hasAttribute("data-pulling") && event.cancelable) event.preventDefault();
  };
  const top = () => {
    const at = stage.scrollTop <= 0;
    stage.toggleAttribute("data-top", at);
    if (at) stage.addEventListener("touchmove", swallow, { passive: false });
    else stage.removeEventListener("touchmove", swallow);
  };
  stage.addEventListener("scroll", top, { passive: true });
  top();
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, tools) {
  const page = PAGE.map(place);
  const strip = place("bar");
  const stage = Object.assign(place("stage"), { tabIndex: -1 });
  stage.setAttribute("role", "dialog");
  stage.setAttribute("aria-label", tools.t("stage.label"));
  const close = Object.assign(document.createElement("button"), { className: "close", type: "button", innerHTML: DOWN });
  close.title = tools.t("stage.close");
  const head = document.createElement("header");
  head.append(close);
  stage.append(head, ...STAGE.map(place));
  root.append(...page, stage, strip, place("offline"));
  bar(strip, tools);
  const open = /** @type {HTMLElement} */ (strip.querySelector(".open"));
  open.setAttribute("aria-controls", stage.id);
  open.setAttribute("aria-expanded", "false");

  /** @param {boolean} on */
  function show(on) {
    stage.toggleAttribute("data-open", on);
    for (const each of [...page, strip]) each.inert = on;
    open.setAttribute("aria-expanded", String(on));
    (on ? stage : open).focus({ preventScroll: true });
  }
  function shut() {
    if (!stage.hasAttribute("data-open")) return;
    show(false);
    history.back();
  }
  history.replaceState({ load: LOAD }, "");
  open.addEventListener("click", () => {
    stage.scrollTop = 0;
    history.pushState({ load: LOAD }, "");
    show(true);
  });
  addEventListener("popstate", (event) => {
    if (stage.hasAttribute("data-open")) show(false);
    if (event.state && event.state.load !== LOAD) history.back();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !stage.hasAttribute("data-open")) return;
    event.preventDefault();
    event.stopPropagation();
    shut();
  }, true);
  close.addEventListener("click", shut);
  pulled(stage, shut);
}
