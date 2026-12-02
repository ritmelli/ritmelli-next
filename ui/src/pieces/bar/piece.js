import { notice } from "../../notice.js";

/** @import { State } from "../../contract.js" */
/** @import { Tools } from "../../main.js" */
/** @import { Reply } from "../../send.js" */

const TICK_MS = 500;
const PLAY = '<path d="M7 4.5v15l12.5-7.5z"/>';
const PAUSE = '<rect x="6" y="5" width="4.2" height="14" rx="1"/><rect x="13.8" y="5" width="4.2" height="14" rx="1"/>';
const SHAPE = `<button class="open" type="button"></button>
<span class="disc" aria-hidden="true"><span class="cover"></span></span>
<span class="title" aria-hidden="true"></span>
<span class="sub" aria-hidden="true"></span>
<button class="mute" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"
stroke-linecap="round" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/>
<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/><path class="slash" d="M4 4l16 16" stroke-width="2.2"/></svg></button>
<button class="play" type="button"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"></svg></button>
<span class="progress" aria-hidden="true"><span></span></span>`;

const sheet = Object.assign(document.createElement("link"), {
  rel: "stylesheet",
  href: new URL("piece.css", import.meta.url).href,
});
document.head.append(sheet);
await new Promise((done) => {
  sheet.onload = sheet.onerror = done;
});

/** @param {State["playback"]} playback */
function busy(playback) {
  return playback?.status === "playing" || playback?.status === "loading";
}

/** @param {Promise<Reply>} sent */
async function told(sent) {
  const reply = await sent;
  if (!reply.ok) notice(reply.error);
}

/** @param {string} src */
function picture(src) {
  const image = Object.assign(new Image(), { alt: "", decoding: "async", referrerPolicy: "no-referrer", src });
  image.addEventListener("error", () => image.remove(), { once: true });
  return image;
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  root.innerHTML = SHAPE;
  /** @param {string} selector */
  const pick = (selector) => /** @type {HTMLElement} */ (root.querySelector(selector));
  const [open, cover, title, sub, mute, progress] = [".open", ".cover", ".title", ".sub", ".mute", ".progress span"].map(pick);
  const play = /** @type {HTMLButtonElement} */ (pick(".play"));
  const icon = /** @type {SVGElement} */ (play.firstElementChild);
  let mark = "";
  let since = 0;
  let thumb = "";
  let ticking = 0;
  mute.title = t("bar.mute");
  mute.setAttribute("aria-label", mute.title);

  function drawTime() {
    const playback = mirror.state.playback;
    const duration = playback?.track?.duration ?? 0;
    const ran = playback?.status === "playing" ? (performance.now() - since) / 1000 : 0;
    const at = (playback?.anchor?.seconds ?? 0) + ran;
    const shown = playback?.repeat ? at % duration : Math.min(at, duration);
    progress.style.setProperty("--played", duration ? String(shown / duration) : "0");
  }

  function draw() {
    const { playback, library, voice } = mirror.state;
    const track = playback?.track;
    const status = playback?.status;
    const over = Boolean(playback?.on_top.length);
    const failed = playback?.error && status !== "playing";
    title.textContent = track?.title ?? t("bar.empty");
    sub.textContent = !track
      ? t(library?.shelf.length ? "bar.hint" : "bar.hint_empty")
      : failed ? t("bar.failed") : track.channel || t("bar.no_channel");
    open.setAttribute("aria-label", `${t("bar.open")}: ${title.textContent}, ${sub.textContent}`);
    if ((track?.thumb ?? "") !== thumb) {
      thumb = track?.thumb ?? "";
      cover.replaceChildren(...(thumb ? [picture(thumb)] : []));
    }
    mute.setAttribute("aria-pressed", String(Boolean(voice?.muted)));
    const word = busy(playback) || over ? "bar.pause"
      : status === "paused" ? "bar.resume" : status === "ended" ? "bar.again" : "bar.play";
    play.disabled = !track && !over;
    play.title = t(word);
    play.setAttribute("aria-label", play.title);
    icon.innerHTML = word === "bar.pause" ? PAUSE : PLAY;
    const anchored = `${status} ${playback?.anchor?.frame} ${playback?.anchor?.seconds}`;
    if (anchored !== mark) {
      mark = anchored;
      since = performance.now();
    }
    clearInterval(ticking);
    ticking = status === "playing" ? setInterval(drawTime, TICK_MS) : 0;
    drawTime();
  }

  mute.addEventListener("click", () => told(send("mute", { on: !mirror.state.voice?.muted })));
  play.addEventListener("click", () => {
    const playback = mirror.state.playback;
    told(playback?.on_top.length && !busy(playback) ? send("pause", {}) : send("toggle", {}));
  });
  mirror.subscribe(draw);
  draw();
}
