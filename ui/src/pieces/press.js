const PRESS_MS = 90;

/**
 * Presses a key under a finger, as v0.7.0 did on the document: a phone gives :active late, once it knows the touch is
 * not a scroll, so a quick tap showed no press. The key under the finger that matches `keys` takes the class `down` as
 * the finger lands and keeps it PRESS_MS at least; a touch that turns into a scroll lifts it at once.
 * @param {HTMLElement} root
 * @param {string} keys
 */
export function pressUnderFinger(root, keys) {
  /** @type {Element | null} */
  let key = null;
  let downAt = 0;
  let lifting = 0;
  /** @param {boolean} now */
  const lift = (now) => {
    clearTimeout(lifting);
    const up = () => key?.classList.remove("down");
    if (now) up();
    else lifting = setTimeout(up, PRESS_MS - (performance.now() - downAt));
  };
  root.addEventListener("pointerdown", (event) => {
    if (event.pointerType !== "touch") return;
    lift(true);
    key = event.target instanceof Element ? event.target.closest(keys) : null;
    key?.classList.add("down");
    downAt = performance.now();
  });
  root.addEventListener("pointerup", (event) => {
    if (event.pointerType === "touch") lift(false);
  });
  root.addEventListener("pointercancel", (event) => {
    if (event.pointerType === "touch") lift(true);
  });
}
