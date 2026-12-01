import { mount as desk } from "./layouts/desk.js";
import { mount as phone } from "./layouts/phone.js";
import { mount as pairing } from "./layouts/public.js";
import { mirror } from "./mirror.js";
import { send } from "./send.js";
import { t } from "./texts.js";

/** @import { Role } from "./mirror.js" */
/** @typedef {{send: typeof send, mirror: typeof mirror, t: typeof t}} Tools */

/** @type {Record<Role, (root: HTMLElement, tools: Tools) => void>} */
const LAYOUTS = { pc: desk, phone, public: pairing };
const app = /** @type {HTMLElement} */ (document.getElementById("app"));

function arrange() {
  const { role } = mirror;
  const shown = document.body.dataset.role;
  if (shown && role !== shown) location.reload();
  if (role && !shown) {
    document.body.dataset.role = role;
    LAYOUTS[role](app, { send, mirror, t });
  }
  if (mirror.rev >= 0) document.body.dataset.ready = "1";
}

mirror.subscribe(arrange);
arrange();
