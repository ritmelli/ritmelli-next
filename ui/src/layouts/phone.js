const PLACES = ["search", "shelf", "queue", "deck", "mix", "bar", "offline"];

/** @param {HTMLElement} root */
export function mount(root) {
  root.append(...PLACES.map((id) => Object.assign(document.createElement("section"), { id })));
}
