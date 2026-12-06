/**
 * A text whose parts in bold are marked <b>…</b>, as the texts of v0.7.0 marked them, as the nodes to append: each
 * marked part in a <b> by its textContent, so no text reaches the page as markup.
 * @param {string} text
 * @returns {(string | HTMLElement)[]}
 */
export function bolded(text) {
  return text
    .split(/<b>(.*?)<\/b>/)
    .map((part, at) => (at % 2 ? Object.assign(document.createElement("b"), { textContent: part }) : part));
}
