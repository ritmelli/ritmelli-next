import { notice } from "../../notice.js";
import { bolded } from "../bold.js";

/** @import { Tools } from "../../main.js" */

const style = Object.assign(document.createElement("link"), { rel: "stylesheet" });
document.head.append(Object.assign(style, { href: new URL("piece.css", import.meta.url).href }));

/**
 * @param {string} tag
 * @param {string} text
 */
function written(tag, text) {
  return Object.assign(document.createElement(tag), { textContent: text });
}

/** @param {string} text */
function paragraph(text) {
  const element = document.createElement("p");
  element.append(...bolded(text));
  return element;
}

/**
 * @param {HTMLElement} root
 * @param {Tools} tools
 */
export function mount(root, { send, mirror, t }) {
  const dialog = Object.assign(document.createElement("dialog"), { id: root.id, ariaLabel: t("welcome.title") });
  const form = Object.assign(document.createElement("form"), { method: "dialog" });
  const found = written("p", "");
  const steps = document.createElement("ol");
  /**
   * @param {string} name
   * @param {...HTMLElement} more
   */
  const step = (name, ...more) => {
    const item = document.createElement("li");
    item.append(written("h3", t(`welcome.${name}.title`)), paragraph(t(`welcome.${name}.text`)), ...more);
    return item;
  };
  steps.append(
    step("devices", found),
    step(
      "game",
      Object.assign(paragraph(t("devices.discord_hint")), { className: "tip" }),
      Object.assign(written("p", t("welcome.game.push_to_talk")), { className: "tip" }),
    ),
    step("first"),
    step("phone"),
  );
  form.append(
    Object.assign(written("h2", t("welcome.title")), { tabIndex: -1, autofocus: true }),
    written("p", t("welcome.intro")),
    steps,
    Object.assign(written("button", t("welcome.start")), { className: "close" }),
  );
  dialog.append(form);
  root.replaceWith(dialog);

  /**
   * @param {string} chosen
   * @param {string} active
   */
  const named = (chosen, active) => (chosen === "default" ? t("welcome.devices.windows_default", { name: active }) : active);

  function devices() {
    const seen = mirror.state.devices;
    if (!seen?.active_mic) return [written("span", t("welcome.devices.no_mic"))];
    const headphones = seen.active_headphones
      ? named(seen.chosen_headphones, seen.active_headphones)
      : t("welcome.devices.no_headphones");
    return [
      written("span", t("welcome.devices.mic", { name: named(seen.chosen_mic, seen.active_mic) })),
      written("span", t("welcome.devices.headphones", { name: headphones })),
    ];
  }

  let asked = false;
  function draw() {
    if (mirror.rev < 0) return;
    const due = !mirror.state.window?.welcome_seen && !mirror.state.library?.shelf.length;
    if (!asked && due) dialog.showModal();
    asked = true;
    if (dialog.open) found.replaceChildren(...devices());
  }

  dialog.addEventListener("close", async () => {
    const reply = await send("dismiss_welcome", {});
    if (!reply.ok) notice(reply.error);
  });
  mirror.subscribe(draw);
  draw();
}
