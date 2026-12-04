/**
 * The notice of an enqueue, for any piece that sends one: its refusal, or that the entry plays now, plays next or was
 * added. On the phone the queue sits under the shelf, and Open scrolls to it; on the desk it is in view, with no Open.
 */

import { notice, noticeDone } from "../../notice.js";

/** @import { Tools } from "../../main.js" */
/** @import { Reply } from "../../send.js" */

/**
 * @param {Reply} reply
 * @param {string} title
 * @param {boolean} next
 * @param {Pick<Tools, "mirror" | "t">} tools
 */
export function noticeQueued(reply, title, next, { mirror, t }) {
  if (!reply.ok) return notice(reply.error);
  const { playing } = /** @type {{playing: boolean}} */ (reply.data);
  const queue = /** @type {HTMLElement} */ (document.getElementById("queue"));
  const open = { label: t("queue.open"), run: () => queue.scrollIntoView() };
  const text = t(playing ? "queue.playing" : next ? "queue.plays_next" : "queue.added", { title });
  noticeDone(text, playing || mirror.role !== "phone" ? undefined : open);
}
