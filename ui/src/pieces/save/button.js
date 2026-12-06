/**
 * The save button of a YouTube video, for any piece: the ⊕ saves it to the shelf, a ring fills while it downloads, the ✓
 * says it is on the shelf, and the ⊕ comes back when its download failed.
 * The video is the ref of the track without its "youtube:": an id, or a pasted link. A link the download brought to the
 * shelf is found by the record_id of its download.
 * The piece places the button, sends save on a click, and paints it again on each change of the mirror. A piece whose ✓
 * takes the record off the shelf paints it with removes, and sends delete on a click of the ✓.
 */

/** @import { LibraryRecord, State } from "../../contract.js" */
/** @import { Tools } from "../../main.js" */

const SAVE = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"
stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.6"/><path d="M12 8v8M8 12h8"/></svg>`;
const ICONS = {
  save: SAVE,
  retry: SAVE,
  downloading: '<span class="ring" aria-hidden="true"></span>',
  saved: `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.6" fill="currentColor"/>
<path d="M7.8 12.3l2.8 2.8 5.6-5.8" fill="none" stroke="#2A1812" stroke-width="2.2" stroke-linecap="round"/></svg>`,
};

document.head.append(
  Object.assign(document.createElement("link"), { rel: "stylesheet", href: new URL("button.css", import.meta.url).href }),
);

/** @param {string} ref */
export function videoOf(ref) {
  return ref.startsWith("youtube:") ? ref.slice("youtube:".length) : "";
}

/**
 * @param {string} video
 * @param {string} title
 */
export function saveButton(video, title) {
  const button = Object.assign(document.createElement("button"), { type: "button", className: "save" });
  Object.assign(button.dataset, { video, title });
  return button;
}

/** @param {HTMLButtonElement} button */
export function saveArgs(button) {
  const { video, title } = button.dataset;
  return video?.includes("://") ? { url: video, title } : { youtube_id: video, title };
}

/**
 * @param {State} state
 * @param {string | undefined} video
 * @returns {{look: keyof typeof ICONS, percent: number, kept: LibraryRecord | undefined}}
 */
export function saveLook(state, video) {
  const download = state.library?.downloads.find((each) => each.id === `youtube:${video}`);
  const kept = state.library?.shelf.find((record) => record.youtube_id === video || record.id === download?.record_id);
  const look = kept ? "saved" : download?.status === "running" ? "downloading" : download?.status === "error" ? "retry" : "save";
  return { look, percent: look === "downloading" ? Math.round((download?.progress ?? 0) * 100) : 0, kept };
}

/**
 * @param {HTMLButtonElement} button
 * @param {State} state
 * @param {Tools["t"]} t
 * @param {boolean} [removes] whether a click on the ✓ takes the record off the shelf
 */
export function paintSave(button, state, t, removes = false) {
  const { video, title = "", drawn = "" } = button.dataset;
  const { look, percent } = saveLook(state, video);
  if (drawn === `${look} ${percent} ${title}`) return;
  if (!drawn.startsWith(`${look} `)) {
    button.className = `save ${look}`;
    button.disabled = (look === "saved" && !removes) || look === "downloading";
    button.innerHTML = ICONS[look];
  }
  button.dataset.drawn = `${look} ${percent} ${title}`;
  button.style.setProperty("--p", `${percent}%`);
  const key = look === "saved" && removes ? "remove" : look;
  button.setAttribute("aria-label", t(`save.button.${key}`, { title, percent }));
}
