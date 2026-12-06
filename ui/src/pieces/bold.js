/**
 * A text whose parts are marked <b>…</b> or <code>…</code>, as the texts of v0.7.0 marked them, as the nodes to
 * append: each marked part in its element by its textContent, so no text reaches the page as markup.
 * @param {string} text
 * @returns {(string | HTMLElement)[]}
 */
export function bolded(text) {
  return text.split(/(<(?:b|code)>.*?<\/(?:b|code)>)/).map((part) => {
    const [, tag, inner] = part.match(/^<(b|code)>(.*)<\/\1>$/) ?? [];
    return tag ? Object.assign(document.createElement(tag), { textContent: inner }) : part;
  });
}
