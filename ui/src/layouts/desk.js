const PLACES = ["deck", "queue", "search", "mix", "shelf", "pairing", "welcome", "usage", "offline", "shutdown"];

/** @param {HTMLElement} root */
export function mount(root) {
  root.append(...PLACES.map((id) => Object.assign(document.createElement("section"), { id })));
}
