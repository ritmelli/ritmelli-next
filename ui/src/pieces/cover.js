/** @typedef {{readonly ref: string, readonly title: string, readonly thumb: string | null}} Covered */

const COLORS = [
  ["#F3A73C", "#2A1812", "#23382E"],
  ["#23382E", "#EEE3CF", "#F3A73C"],
  ["#5E1C25", "#EEE3CF", "#F3A73C"],
  ["#CFC7B8", "#2A1812", "#5E1C25"],
  ["#1E4A52", "#EEE3CF", "#F3A73C"],
];

/** @param {string} text */
function hashed(text) {
  let hash = 2166136261;
  for (const sign of text) hash = Math.imul(hash ^ (sign.codePointAt(0) ?? 0), 16777619);
  return hash >>> 0;
}

/**
 * The colors of the cover drawn for a track with no picture, picked by the id in its ref, as v0.7.0 picked them.
 * @param {string} ref
 */
export function coverColors(ref) {
  const hash = hashed(ref.slice(ref.indexOf(":") + 1));
  return { hash, colors: COLORS[hash % COLORS.length] };
}

/**
 * @param {string} className
 * @param {number} size
 * @param {number} left
 * @param {number} top
 */
function ball(className, size, left, top) {
  const made = Object.assign(document.createElement("span"), { className });
  made.style.cssText = `width:${size}cqw;height:${size}cqw;left:${left}cqw;top:${top}cqw`;
  return made;
}

/**
 * @param {number} hash
 * @param {string} dot
 * @param {string} title
 */
function drawn(hash, dot, title) {
  const size = 28 + ((hash >> 4) % 10);
  const left = 50 + ((hash >> 8) % (43 - size));
  const top = 8 + ((hash >> 12) % 8);
  const ring = Math.round(size * 0.82);
  const full = ball("ball", size, left, top);
  full.style.background = dot;
  const name = Object.assign(document.createElement("span"), { className: "name", textContent: title });
  return [full, ball("ring", ring, left - ring * 0.55, top + size * 0.38), name];
}

/**
 * @param {Covered} track
 * @param {boolean} short
 */
export function cover(track, short) {
  const box = Object.assign(document.createElement("span"), { className: "cover" });
  const lettered = () => {
    const { hash, colors: [back, front, dot] } = coverColors(track.ref);
    const title = track.title.trim();
    Object.assign(box.style, { background: back, color: front });
    box.replaceChildren(...(short ? [title.charAt(0).toUpperCase()] : drawn(hash, dot, title)));
  };
  if (!track.thumb) {
    lettered();
    return box;
  }
  const image = Object.assign(new Image(), { alt: "", decoding: "async", referrerPolicy: "no-referrer" });
  image.addEventListener("error", lettered, { once: true });
  image.src = track.thumb;
  box.append(image);
  return box;
}
