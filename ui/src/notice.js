import { said } from "./texts.js";

/** @import { Message } from "./contract.js" */

const SHOWN_MS = 6000;

const box = Object.assign(document.createElement("p"), { id: "notice", hidden: true });
box.setAttribute("role", "status");
document.body.append(box);
let hideTimer = 0;

/** @param {Message} error */
export function notice(error) {
  box.textContent = said(error);
  box.hidden = false;
  clearTimeout(hideTimer);
  hideTimer = setTimeout(() => {
    box.hidden = true;
  }, SHOWN_MS);
}
