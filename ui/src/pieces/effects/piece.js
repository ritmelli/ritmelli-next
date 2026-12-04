import { notice } from "../../notice.js";
import { dress } from "../../pixel/sheets/stompboxes.js";
import { elsewhere } from "../deck/piece.js";

/** @import { VoiceVoiceEffectOption } from "../../contract.js" */
/** @import { Tools } from "../../main.js" */
/** @import { Reply } from "../../send.js" */

const NONE = "none";

const sheet = Object.assign(document.createElement("link"), {
  rel: "stylesheet",
  href: new URL("piece.css", import.meta.url).href,
});
document.head.append(sheet);
await new Promise((done) => {
  sheet.onload = sheet.onerror = done;
});

/** @param {Reply} reply */
function answered(reply) {
  if (!reply.ok) notice(reply.error);
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  root.setAttribute("aria-label", t("effects.label"));
  const halves = [0, 1].map(() => Object.assign(document.createElement("div"), { className: "half" }));
  root.append(...halves);
  let drawn = "";

  /** @param {string} id */
  function pick(id) {
    const on = mirror.state.voice?.effect ?? NONE;
    const wanted = id === on ? NONE : id;
    if (wanted !== on) send("voice_effect", { id: wanted }).then(answered);
  }

  /**
   * @param {string} id
   * @param {string} name
   */
  function stompbox(id, name) {
    const button = Object.assign(document.createElement("button"), { type: "button", value: id, textContent: name });
    button.setAttribute("aria-label", name.replaceAll("\u00AD", ""));
    button.addEventListener("click", () => pick(id));
    return button;
  }

  /** @param {VoiceVoiceEffectOption} each */
  function described(each) {
    const button = stompbox(each.id, t(`effect.${each.id}.name`));
    const text = t(`effect.${each.id}.desc`);
    const said = Object.assign(document.createElement("span"), { id: `effect-${each.id}`, hidden: true });
    said.textContent = button.title = text;
    button.setAttribute("aria-describedby", said.id);
    button.append(said);
    if (each.look) {
      button.style.setProperty("--color", each.look.color);
      button.style.setProperty("--ink", each.look.ink);
    }
    if (each.latency_ms > 0) {
      const delay = Object.assign(document.createElement("span"), { id: `${said.id}-delay`, className: "delay" });
      delay.textContent = t("effects.delay", { ms: Math.round(each.latency_ms) });
      button.setAttribute("aria-describedby", `${said.id} ${delay.id}`);
      button.append(delay);
    }
    return button;
  }

  /** @param {readonly VoiceVoiceEffectOption[]} effects */
  function lay(effects) {
    /** @type {Map<string, HTMLButtonElement[]>} */
    const groups = new Map();
    for (const each of effects) groups.set(each.group, [...(groups.get(each.group) ?? []), described(each)]);
    /** @type {HTMLElement[][]} */
    const parts = [[stompbox(NONE, t("effects.none"))], []];
    let before = 0;
    for (const [group, buttons] of groups) {
      const box = Object.assign(document.createElement("div"), { className: "group" });
      box.append(Object.assign(document.createElement("h3"), { textContent: t(`effect.group.${group}`) }), ...buttons);
      parts[before < effects.length / 2 ? 0 : 1].push(box);
      before += buttons.length;
    }
    halves.forEach((half, index) => half.replaceChildren(...parts[index]));
  }

  function draw() {
    const voice = mirror.state.voice;
    const effects = voice?.effects ?? [];
    const listed = JSON.stringify(effects.map((each) => [each.id, each.group]));
    if (listed !== drawn) {
      drawn = listed;
      lay(effects);
    }
    for (const button of root.querySelectorAll("button")) {
      button.setAttribute("aria-pressed", String(button.value === (voice?.effect ?? NONE)));
      button.toggleAttribute("data-asked", button.value === voice?.asked);
    }
  }

  document.addEventListener("keydown", (event) => {
    const held = event.ctrlKey || event.metaKey || event.altKey;
    if (event.key !== "0" || event.repeat || held || elsewhere(event.target)) return;
    event.preventDefault();
    pick(NONE);
  });
  mirror.subscribe(draw);
  draw();
  dress(root, () => mirror.state.voice?.effects ?? []);
}
