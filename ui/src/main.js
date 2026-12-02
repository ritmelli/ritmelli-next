import { mirror } from "./mirror.js";
import { send } from "./send.js";
import { t } from "./texts.js";

/** @import { Role } from "./mirror.js" */
/** @typedef {{send: typeof send, mirror: typeof mirror, t: typeof t}} Tools */
/** @typedef {{mount: (root: HTMLElement, tools: Tools) => void}} Layout */

/** @type {Record<Role, () => Promise<Layout>>} */
const LAYOUTS = {
  pc: () => import("./layouts/desk.js"),
  phone: () => import("./layouts/phone.js"),
  public: () => import("./layouts/public.js"),
};
const app = /** @type {HTMLElement} */ (document.getElementById("app"));
let mounted = false;

async function arrange() {
  const { role } = mirror;
  const shown = document.body.dataset.role;
  if (shown && role !== shown) location.reload();
  if (role && !shown) {
    document.body.dataset.role = role;
    const { mount } = await LAYOUTS[role]();
    mount(app, { send, mirror, t });
    mounted = true;
  }
  if (mounted && mirror.rev >= 0) document.body.dataset.ready = "1";
}

mirror.subscribe(arrange);
arrange();
