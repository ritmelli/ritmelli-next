/**
 * The RCA pair of the phone stage, as v0.7.0 drew it: the white and the red wire leave from behind the bottom right of
 * the turntable, run down the channel in the right side of the stage, and go into the top of the receiver, each drawn
 * as one line.
 * A wire is a band of 6 cells by the distance to its line: the outline, the light on the side of the light from the top
 * left, the body, the light shade, the dark shade and the outline, with the hard shadow one cell down and right. The
 * cells are 4/3 px, 4 px on a phone of density 3, and not the CELL of the engine, so the canvas is the sheet's own.
 * The curves at both ends are those of v0.7.0, from the bottom of the lid of the deck and from the top of the mix,
 * joined by a straight line in the channel. On a screen where the turntable stops more than TURNTABLE_GAP px short of
 * the last column, the wires leave from behind it all the same, as far inside its corner as on a phone 390 px wide.
 * The canvas lies under the pieces of the stage, so the turntable and the receiver cover the ends of the pair, and it
 * takes no click. The sheet measures again when the deck changes size, which is when the lid or the mix can move, and
 * paints again when the browser may have thrown the drawing away: on contextrestored, and when the page shows again.
 */

/** @typedef {[number, number]} Point */
/** @typedef {[number, number, number]} Color */

const CELL = 4 / 3;
const OUTLINE = /** @type {Color} */ ([16, 14, 14]);
const SHADOW = /** @type {Color} */ ([12, 5, 2]);
const SHADOW_ALPHA = 115;
const WIRES = {
  white: /** @type {Color[]} */ ([[255, 252, 245], [240, 234, 226], [205, 201, 188], [130, 132, 126]]),
  red: /** @type {Color[]} */ ([[250, 90, 88], [246, 50, 50], [214, 16, 18], [128, 0, 0]]),
};
const TURNTABLE_GAP = 24;
const CANVAS = "position: absolute; z-index: -1; pointer-events: none; image-rendering: pixelated";

/**
 * @param {Point} a
 * @param {Point} c1
 * @param {Point} c2
 * @param {Point} b
 * @returns {Point[]}
 */
function bezier(a, c1, c2, b, n = 20) {
  /** @type {Point[]} */
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, u = 1 - t;
    /** @param {0 | 1} k */
    const at = (k) => u * u * u * a[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t * t * t * b[k];
    out.push([at(0), at(1)]);
  }
  return out;
}

/**
 * Each cell near the line, with its distance to it in cells, signed + on the side of the light.
 * @param {Point[]} points
 * @param {number} W
 * @param {number} H
 */
function band(points, W, H) {
  /** @type {Map<number, number>} */
  const d = new Map();
  const r = 3 * CELL;
  for (let i = 0; i < points.length - 1; i++) {
    const [ax, ay] = points[i], [bx, by] = points[i + 1], dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
    const L = Math.sqrt(L2);
    let nx = -dy / L, ny = dx / L;
    if (nx + ny > 0) [nx, ny] = [-nx, -ny];
    for (let j = Math.max(0, Math.floor((Math.min(ay, by) - r) / CELL)); j <= Math.min(H - 1, Math.floor((Math.max(ay, by) + r) / CELL)); j++)
      for (let k = Math.max(0, Math.floor((Math.min(ax, bx) - r) / CELL)); k <= Math.min(W - 1, Math.floor((Math.max(ax, bx) + r) / CELL)); k++) {
        const cx = (k + 0.5) * CELL, cy = (j + 0.5) * CELL, t = Math.max(0, Math.min(1, ((cx - ax) * dx + (cy - ay) * dy) / L2));
        const ex = cx - ax - t * dx, ey = cy - ay - t * dy, s = Math.hypot(ex, ey) / CELL, o = d.get(j * W + k);
        if (s <= 3 && (o === undefined || s < Math.abs(o))) d.set(j * W + k, ex * nx + ey * ny >= 0 ? s : -s);
      }
  }
  return d;
}

/**
 * At the bottom of a curve the distance falls on one side, and the middle column took one cell more than both
 * neighbours: where the two agree, the column takes the one at its left.
 * @param {Map<number, number>} d
 * @param {number} W
 */
function untooth(d, W) {
  /** @type {Map<number, {t: number, b: number}>} */
  const columns = new Map();
  for (const i of d.keys()) {
    const k = i % W, j = (i / W) | 0, c = columns.get(k);
    if (c) [c.t, c.b] = [Math.min(c.t, j), Math.max(c.b, j)];
    else columns.set(k, { t: j, b: j });
  }
  for (const [k, c] of columns) {
    const e = columns.get(k - 1), f = columns.get(k + 1);
    if (!e || !f || e.t !== f.t || e.b !== f.b || (c.t === e.t && c.b === e.b) || Math.abs(c.t - e.t) > 1 || Math.abs(c.b - e.b) > 1) continue;
    for (let j = Math.min(c.t, e.t); j <= Math.max(c.b, e.b); j++) {
      const i = j * W + k, v = d.get(i - 1);
      if (v === undefined) d.delete(i);
      else d.set(i, v);
    }
  }
}

/**
 * @param {HTMLCanvasElement} canvas
 * @param {number} width
 * @param {number} height
 * @param {{points: Point[], colors: Color[]}[]} wires
 */
function draw(canvas, width, height, wires) {
  const W = Math.ceil(width / CELL), H = Math.ceil(height / CELL);
  const px = new Uint8ClampedArray(W * H * 4);
  /**
   * @param {number} i
   * @param {Color} color
   */
  const put = (i, [r, g, b], a = 255) => px.set([r, g, b, a], i * 4);
  const lines = wires.map(({ points, colors }) => /** @type {const} */ ([band(points, W, H), colors]));
  for (const [d] of lines) untooth(d, W);
  for (const [d] of lines)
    for (const i of d.keys()) {
      const k = i + W + 1;
      if (px[k * 4 + 3] === 0) put(k, SHADOW, SHADOW_ALPHA);
    }
  for (const [d, [light, body, shade, dark]] of lines)
    for (const [i, s] of d) put(i, Math.abs(s) > 2 ? OUTLINE : s > 1 ? light : s > 0 ? body : s > -1 ? shade : dark);
  Object.assign(canvas, { width: W, height: H });
  Object.assign(canvas.style, { width: `${W * CELL}px`, height: `${H * CELL}px` });
  /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d")).putImageData(new ImageData(px, W, H), 0, 0);
}

/**
 * @param {HTMLElement} stage
 * @param {HTMLElement} deck
 * @param {HTMLElement} mix
 */
export function cables(stage, deck, mix) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = CANVAS;
  stage.append(canvas);
  const measure = () => {
    const lid = deck.querySelector(":scope > .lid");
    if (!lid) return;
    const s = stage.getBoundingClientRect(), t = lid.getBoundingClientRect(), m = mix.getBoundingClientRect();
    const edge = stage.clientWidth - 1, plug = Math.min(edge, Math.round(m.right - s.left) + 15);
    const from = Math.min(edge, Math.round(t.right - s.left) + TURNTABLE_GAP);
    const bottom = t.bottom - s.top + stage.scrollTop, top = m.top - s.top + stage.scrollTop;
    const x0 = Math.min(plug, from) - 72, y0 = Math.round((bottom - 30) * 3) / 3;
    /** @type {(x: number, y: number) => Point} */
    const at = (x, y) => [x - x0, y - y0];
    /** @param {Point[]} p */
    const wire = (p) => [...bezier(p[0], p[1], p[2], p[3]), ...bezier(p[4], p[5], p[6], p[7])];
    Object.assign(canvas.style, { left: `${x0}px`, top: `${y0}px` });
    draw(canvas, edge - x0, top + 20 - y0, [
      {
        points: wire([at(from - 55, bottom - 20), at(from - 47, bottom + 4), at(edge - 18, bottom - 4), at(edge - 14, bottom + 24),
          at(edge - 14, top - 31), at(edge - 17, top - 7), at(plug - 46, top - 15), at(plug - 54, top + 11)]),
        colors: WIRES.white,
      },
      {
        points: wire([at(from - 39, bottom - 20), at(from - 33, bottom - 2), at(edge - 9.33, bottom - 8), at(edge - 7.33, bottom + 24),
          at(edge - 7.33, top - 31), at(edge - 9.33, top - 1), at(plug - 31, top - 11), at(plug - 38, top + 11)]),
        colors: WIRES.red,
      },
    ]);
  };
  new ResizeObserver(measure).observe(deck);
  canvas.addEventListener("contextrestored", measure);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) measure();
  });
}
