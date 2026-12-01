/** @param {HTMLElement} root */
export function mount(root) {
  root.append(Object.assign(document.createElement("section"), { id: "pairing" }));
}
