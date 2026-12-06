import { bolded } from "../bold.js";

/** @import { Tools } from "../../main.js" */

const LOGS = "%LOCALAPPDATA%\\Ritmelli\\logs";
/** @type {Navigator & {connection?: EventTarget & {type?: string}}} */
const browser = navigator;

const sheet = Object.assign(document.createElement("link"), { rel: "stylesheet" });
sheet.href = new URL("piece.css", import.meta.url).href;
document.head.append(sheet);
for (const font of ['37.333px "Jersey 10"', ".9375rem Archivo"]) document.fonts.load(font);
const grain = new Image();
grain.src = new URL("../../grain.webp", import.meta.url).href;

function phoneKey() {
  if (!browser.onLine) return "offline.phone.no_connection";
  return browser.connection?.type === "cellular" ? "offline.phone.mobile_data" : "offline.phone.text";
}

/** @param {Tools["mirror"]} mirror */
function keys(mirror) {
  if (mirror.state.window?.closing) return ["offline.off_title", "offline.off_text"];
  if (mirror.role === "pc") return ["offline.stopped", "offline.down_text"];
  return ["offline.phone.title", phoneKey()];
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { mirror, t }) {
  root.innerHTML = `<div class="card" role="alertdialog" aria-modal="true" aria-labelledby="offline-title"
    aria-describedby="offline-text"><h2 id="offline-title"></h2><p id="offline-text"></p><p class="retrying"></p></div>`;
  const [title, text, retrying] = root.querySelectorAll("h2, p");
  retrying.textContent = t("offline.retrying");

  function draw() {
    root.hidden = mirror.online;
    const [heading, body] = keys(mirror);
    title.textContent = t(heading);
    text.replaceChildren(...bolded(t(body, { folder: LOGS })));
  }

  mirror.subscribe(draw);
  addEventListener("online", draw);
  addEventListener("offline", draw);
  browser.connection?.addEventListener("change", draw);
  draw();
}
