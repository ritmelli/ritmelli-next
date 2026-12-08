/**
 * The RCA pair of the phone stage, as v0.7.0 drew it: the white and the red wire leave from behind the bottom right of
 * the turntable, run down the channel in the right side of the stage, and go into the top of the receiver, each drawn
 * as one line.
 * A wire is a band of 6 cells by the distance to its line: the outline, the light on the side of the light from the top
 * left, the body, the light shade, the dark shade and the outline, with the hard shadow one cell down and right. The
 * cells are WIRE_CELL (4/3 px, 4 px on a phone of density 3), and not the CELL of the engine, so the canvas is the
 * sheet's own.
 * The curves at both ends are those of v0.7.0, from the bottom of the lid of the deck and from the top of the mix,
 * joined by a straight line in the channel. On a screen where the turntable stops more than TURNTABLE_GAP px short of
 * the last column, the wires leave from behind it all the same, as far inside its corner as on a phone 390 px wide.
 * The canvas lies under the pieces of the stage, so the turntable and the receiver cover the ends of the pair, and it
 * takes no click. The sheet measures again when the deck changes size, which is when the lid or the mix can move, and
 * paints again when the browser may have thrown the drawing away: on contextrestored, and when the page shows again.
 * The loop is the still piece of v0.7.0 that crosses the gap between the receiver and the effects: a white and a red
 * wire, each with its plug, on a canvas of its own in the effects. As in v0.7.0, the canvas reaches 4 px past each side
 * of a box of 116 x 48 px whose right is 18 px inside the effects and whose top is 31 px above them, and its points are
 * those of v0.7.0 moved by those 4 px. It lies over the box and the shadow of the effects and under what they hold, cut
 * at their top edge, so the wires end there, behind the felt; the receiver stands over it, where the plugs go in. A
 * plug is a body of 13 x 9 px turned by its angle from its tip: the steel, lit on the side of the light, the ring in the
 * body color of its wire, and the cap in its light shade, with the outline around.
 * On the one-deck desk, deskCables lays the pair of v0.7.0 from 900 px, with a plug at each end, under the turntable
 * and the mix. On the two-deck desk, it lays the red and white RCA pair of v0.7.0 (cabosDaMesa) in 2 px cells from the
 * bottom of the quick sounds box into two steel jacks on the right side of the mix.
 */

import { CELL } from "../engine.js";
import { DESK_HEIGHT, EPS, bspline, cableGrid, even, mixerPlug, paintedBox, rightJacks } from "./board.js";

/** @typedef {[number, number]} Point */
/** @typedef {[number, number, number]} Color */
/** @typedef {{tip: Point, angle: number, colors: Color[]}} Plug */

const WIRE_CELL = 4 / 3;
const CURVE_STEPS = 20;
const OUTLINE_TONE = /** @type {Color} */ ([16, 14, 14]);
const SHADOW_TONE = /** @type {Color} */ ([12, 5, 2]);
const SHADOW_ALPHA = 115;
const WIRES = {
  white: /** @type {Color[]} */ ([[255, 252, 245], [240, 234, 226], [205, 201, 188], [130, 132, 126]]),
  red: /** @type {Color[]} */ ([[250, 90, 88], [246, 50, 50], [214, 16, 18], [128, 0, 0]]),
};
const DESK_WIRES = {
  red: /** @type {readonly Color[]} */ ([[246, 122, 106], [226, 66, 58], [196, 36, 32], [128, 16, 14]]),
  white: /** @type {readonly Color[]} */ ([[255, 253, 248], [242, 237, 228], [222, 215, 203], [168, 161, 148]]),
};
const METAL = /** @type {Color[]} */ ([[238, 236, 230], [200, 198, 192], [140, 138, 132]]);
const TURNTABLE_GAP = 24;
const CASE_SHADOW = 2;
const CANVAS = "position: absolute; z-index: -1; pointer-events: none; image-rendering: pixelated";
const LOOP_CANVAS = `${CANVAS}; right: 14px; top: -35px; clip-path: inset(0 0 21px)`;

/**
 * @param {Point} a
 * @param {Point} c1
 * @param {Point} c2
 * @param {Point} b
 * @returns {Point[]}
 */
function bezier(a, c1, c2, b) {
  /** @type {Point[]} */
  const out = [];
  for (let i = 0; i <= CURVE_STEPS; i++) {
    const t = i / CURVE_STEPS, u = 1 - t;
    /** @param {0 | 1} k */
    const at = (k) => u * u * u * a[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t * t * t * b[k];
    out.push([at(0), at(1)]);
  }
  return out;
}

const LOOP = {
  wires: [
    { points: bezier([28.5, 14], [31, 24], [43, 26], [42, 38]), colors: WIRES.white },
    { points: bezier([45, 14], [48, 25], [57, 26], [55, 38]), colors: WIRES.red },
  ],
  plugs: /** @type {Plug[]} */ ([
    { tip: [31, 2], angle: 72, colors: WIRES.white },
    { tip: [47, 2], angle: 70, colors: WIRES.red },
  ]),
};

/**
 * Each cell near the line, with its distance to it in cells, signed + on the side of the light.
 * @param {Point[]} points
 * @param {number} W
 * @param {number} H
 * @param {number} cell
 */
function band(points, W, H, cell) {
  /** @type {Map<number, number>} */
  const d = new Map();
  const r = 3 * cell;
  for (let i = 0; i < points.length - 1; i++) {
    const [ax, ay] = points[i], [bx, by] = points[i + 1], dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
    const L = Math.sqrt(L2);
    let nx = -dy / L, ny = dx / L;
    if (nx + ny > 0) [nx, ny] = [-nx, -ny];
    for (let j = Math.max(0, Math.floor((Math.min(ay, by) - r) / cell)); j <= Math.min(H - 1, Math.floor((Math.max(ay, by) + r) / cell)); j++)
      for (let k = Math.max(0, Math.floor((Math.min(ax, bx) - r) / cell)); k <= Math.min(W - 1, Math.floor((Math.max(ax, bx) + r) / cell)); k++) {
        const cx = (k + 0.5) * cell, cy = (j + 0.5) * cell, t = Math.max(0, Math.min(1, ((cx - ax) * dx + (cy - ay) * dy) / L2));
        const ex = cx - ax - t * dx, ey = cy - ay - t * dy, s = Math.hypot(ex, ey) / cell, o = d.get(j * W + k);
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
 * Paints the wires, then each plug over them: from its tip, a body of metal 13 by 9 px, lit on the side of the light,
 * with the ring in the body of its wire from 3 to 5.4 px, and the cap in the light shade of its wire up to 19 px,
 * narrowing, all inside the outline.
 * @param {HTMLCanvasElement} canvas
 * @param {number} width
 * @param {number} height
 * @param {{points: Point[], colors: Color[]}[]} wires
 * @param {Plug[]} [plugs]
 * @param {number} [cell]
 */
function draw(canvas, width, height, wires, plugs = [], cell = WIRE_CELL) {
  const W = Math.ceil(width / cell), H = Math.ceil(height / cell);
  const px = new Uint8ClampedArray(W * H * 4);
  /**
   * @param {number} i
   * @param {Color} color
   */
  const put = (i, [r, g, b], a = 255) => px.set([r, g, b, a], i * 4);
  const lines = wires.map(({ points, colors }) => /** @type {const} */ ([band(points, W, H, cell), colors]));
  for (const [d] of lines) untooth(d, W);
  for (const [d] of lines)
    for (const i of d.keys()) {
      const k = i + W + 1;
      if (px[k * 4 + 3] === 0) put(k, SHADOW_TONE, SHADOW_ALPHA);
    }
  for (const [d, [light, body, shade, dark]] of lines)
    for (const [i, s] of d) put(i, Math.abs(s) > 2 ? OUTLINE_TONE : s > 1 ? light : s > 0 ? body : s > -1 ? shade : dark);
  for (const { tip: [tx, ty], angle, colors } of plugs) {
    const a = (angle * Math.PI) / 180, cs = Math.cos(a), sn = Math.sin(a), side = sn < cs ? -1 : 1;
    /** @type {Map<number, Color>} */
    const inside = new Map();
    for (let j = Math.max(0, Math.floor((ty - 22) / cell)); j <= Math.min(H - 1, Math.floor((ty + 22) / cell)); j++)
      for (let k = Math.max(0, Math.floor((tx - 22) / cell)); k <= Math.min(W - 1, Math.floor((tx + 22) / cell)); k++) {
        const ex = (k + 0.5) * cell - tx, ey = (j + 0.5) * cell - ty, lx = ex * cs + ey * sn, ly = -ex * sn + ey * cs;
        const u = (ly - 4.5) * side;
        if (lx >= 0 && lx <= 13 && ly >= 0 && ly <= 9)
          inside.set(j * W + k, lx >= 3 && lx <= 5.4 ? colors[1] : u > 1.5 ? METAL[0] : u < -1.5 ? METAL[2] : METAL[1]);
        else if (lx > 13 && lx <= 19 && Math.abs(ly - 4.5) <= 3.1 - (lx - 13) * 0.15) inside.set(j * W + k, colors[2]);
      }
    for (const i of inside.keys())
      for (const v of [i - 1, i + 1, i - W, i + W]) if (v >= 0 && v < W * H && !inside.has(v)) put(v, OUTLINE_TONE);
    for (const [i, color] of inside) put(i, color);
  }
  Object.assign(canvas, { width: W, height: H });
  Object.assign(canvas.style, { width: `${W * cell}px`, height: `${H * cell}px` });
  /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d")).putImageData(new ImageData(px, W, H), 0, 0);
}

/**
 * @param {HTMLElement} stage
 * @param {HTMLElement} deck
 * @param {HTMLElement} mix
 * @param {HTMLElement} effects
 */
export function cables(stage, deck, mix, effects) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = CANVAS;
  stage.append(canvas);
  const loop = document.createElement("canvas");
  loop.setAttribute("aria-hidden", "true");
  loop.style.cssText = LOOP_CANVAS;
  effects.append(loop);
  const paintLoop = () => draw(loop, 124, 56, LOOP.wires, LOOP.plugs);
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
  paintLoop();
  new ResizeObserver(measure).observe(deck);
  canvas.addEventListener("contextrestored", measure);
  loop.addEventListener("contextrestored", paintLoop);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) return;
    measure();
    paintLoop();
  });
}

/**
 * The RCA pair of the desk, as v0.7.0 drew it from 900 px:
 * - on the one-deck desk, each wire leaves a plug in the right side of the turntable, hangs in the gap, under what
 *   stands there, and goes into a plug in the left side of the mix. The turntable is the top of the case of the deck,
 *   5 by 4 as the turntable of v0.7.0; the case ends CASE_SHADOW cells of the engine inside the whole cells of the deck,
 *   where its hard shadow begins. The curves are shares of the gap, so the pair always reaches both sides, and with a
 *   narrow gap the plugs go further in. On a window just wide enough for the desk the mix wraps under the effects,
 *   lower than v0.7.0 ever laid its receiver, and the canvas reaches down to its plugs; when the receiver scrolls, the
 *   pair tracks the mix, stays inside the top and bottom of the receiver, and hides while the mix's plugs lie outside
 *   the receiver's visible bounds. The cell is the whole px of the screen nearest to 4/3 px, and the corner of the
 *   canvas falls on the grid of the screen;
 * - on the two-deck desk, the red and white wires (cabosDaMesa of v0.7.0) leave cream ribbed plugs under the quick
 *   sounds box in 2 px cells, drop with slack without crossing, and enter two steel jacks on the right side of the mix;
 *   when no quick sounds are shown, the canvas clears to 0 x 0.
 * The sheet measures again when the window, the deck, the mix, the quick sounds or the first half of the effects
 * changes size, when the receiver scrolls, when the fonts arrive, and when the sheet of the deck moves it to its grid;
 * it paints only when the measure changes, as v0.7.0, and again as the pair of the stage does. desk.css hides the
 * canvas under 900 px.
 * @param {HTMLElement} desk
 * @param {HTMLElement} deck
 * @param {HTMLElement} mix
 * @param {HTMLElement} shelf
 */
export function deskCables(desk, deck, mix, shelf) {
  const receiver = /** @type {HTMLElement} */ (mix.parentElement);
  const quick = /** @type {HTMLElement} */ (shelf.querySelector(".quick"));
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = CANVAS;
  desk.append(canvas);
  let drawn = "";
  /** @param {string} state */
  const clear = (state) => {
    if (drawn === state) return;
    drawn = state;
    Object.assign(canvas, { width: 0, height: 0 });
    Object.assign(canvas.style, { left: "0px", top: "0px", width: "0px", height: "0px" });
  };
  const measure = () => {
    if (document.hidden || !canvas.checkVisibility()) return;
    if (getComputedStyle(desk).getPropertyValue("--desk-width")) {
      if (!quick.offsetWidth) {
        clear("empty");
        return;
      }
      const P = paintedBox(quick), M = paintedBox(mix);
      const { v, b } = rightJacks(M, P);
      const measured = ["two", Math.round(P.left), Math.round(P.width), Math.round(P.bottom), Math.round(M.right), v].join();
      if (measured === drawn) return;
      drawn = measured;
      const x0 = even(M.right - 10), x1 = even(P.left + P.width * 0.5), y0 = even(P.bottom - 6);
      const W = (x1 - x0) / CELL, H = (DESK_HEIGHT - y0) / CELL;
      const T = cableGrid(W, H);
      /** @param {number} px */
      const cx = (px) => Math.floor((px - x0) / CELL + EPS);
      /** @param {number} px */
      const cy = (px) => Math.floor((px - y0) / CELL + EPS);
      T.jack(cx(M.right) - 5, cy(v));
      T.jack(cx(M.right) - 5, cy(b));
      /** @type {readonly [number, number, readonly Color[], number][]} */
      const pair = [
        [0.15, v, DESK_WIRES.red, 6],
        [0.29, b, DESK_WIRES.white, 8],
      ];
      for (const [share, jackY, colors, dip] of pair) {
        const a = mixerPlug(T, cx(P.left + P.width * share), cy(P.bottom), 1);
        const plug = mixerPlug(T, cx(M.right), cy(jackY), 2);
        const yb = plug.y + dip;
        const wireId = T.piece(T.wire(bspline([
          [a.x, a.y], [a.x, a.y + 4], [a.x - 1, yb - 3], [a.x - 6, yb],
          [plug.x + 9, yb - 1], [plug.x + 3, plug.y + 1], [plug.x, plug.y],
        ]), colors));
        T.piece(a.m, [wireId]);
        T.piece(plug.m, [wireId]);
      }
      T.shadow();
      Object.assign(canvas.style, { left: `${x0}px`, top: `${y0}px`, width: `${W * CELL}px`, height: `${H * CELL}px` });
      T.commit(canvas);
      return;
    }
    const o = desk.getBoundingClientRect(), t = deck.getBoundingClientRect(), m = mix.getBoundingClientRect();
    const r = receiver.getBoundingClientRect();
    const ratio = devicePixelRatio, cell = Math.max(1, Math.round(ratio * WIRE_CELL)) / ratio;
    /** @param {number} px */
    const whole = (px) => Math.round(px * ratio) / ratio;
    const width = (Math.floor(deck.clientWidth / CELL) - CASE_SHADOW) * CELL, height = width * 0.8;
    const right = t.left - o.left + width, top = t.top - o.top, left = m.left - o.left, mixTop = m.top - o.top;
    const recTop = r.top - o.top, recBottom = r.bottom - o.top;
    const clipped = mixTop + 44 < recTop || mixTop + 61 > recBottom;
    if (clipped) {
      clear("hidden");
      return;
    }
    const low = top + Math.min(190, Math.max(120, height * 0.3));
    const bottom = Math.min(recBottom, Math.max(low, mixTop + 61) + 32);
    const measured = [right, top, width, left, mixTop, bottom, ratio].join();
    if (measured === drawn) return;
    drawn = measured;
    const x0 = whole(right - 32), y0 = whole(Math.max(recTop, Math.min(top, mixTop) + 20));
    const into = Math.max(3, (78 - (left - right)) / 2);
    /**
     * A plug by the middle of its tip, with its tail, where its wire leaves.
     * @param {number} x
     * @param {number} y
     * @param {number} angle
     * @param {Color[]} colors
     */
    const plug = (x, y, angle, colors) => {
      const a = (angle * Math.PI) / 180, cs = Math.cos(a), sn = Math.sin(a);
      return {
        tip: /** @type {Point} */ ([x - x0 + 4.5 * sn, y - y0 - 4.5 * cs]), angle, colors,
        tail: /** @type {Point} */ ([x - x0 + 18 * cs, y - y0 + 18 * sn]),
      };
    };
    /**
     * From the tail of `from` down to `y` and on to the tail of `to`, through shares of the gap between them.
     * @param {{tail: Point, colors: Color[]}} from
     * @param {{tail: Point}} to
     * @param {number} y
     * @param {[number, number, number, number, number]} shares
     */
    const wire = ({ tail: [xa, ya], colors }, { tail: [xb, yb] }, y, [k1, k2, k3, k4, k5]) => {
      /** @param {number} k */
      const x = (k) => xa + k * (xb - xa);
      return { points: [...bezier([xa, ya], [x(k1), ya + 1], [x(k2), y], [x(k3), y]), ...bezier([x(k3), y], [x(k4), y], [x(k5), yb + 2], [xb, yb])], colors };
    };
    const plugs = [
      plug(right - into, top + 40, 8, WIRES.white), plug(right - into, top + 58, 8, WIRES.red),
      plug(left + into, mixTop + 44, 172, WIRES.white), plug(left + into, mixTop + 61, 170, WIRES.red),
    ];
    Object.assign(canvas.style, { left: `${x0}px`, top: `${y0}px` });
    draw(canvas, left + 32 - x0, bottom - y0, [
      wire(plugs[0], plugs[2], low - y0, [0.37, 0.29, 0.58, 0.81, 0.76]),
      wire(plugs[1], plugs[3], low + 18 - y0, [0.26, 0.18, 0.52, 0.82, 0.79]),
    ], plugs, cell);
  };
  const again = () => {
    drawn = "";
    measure();
  };
  const resized = new ResizeObserver(measure);
  resized.observe(deck);
  resized.observe(mix);
  resized.observe(quick);
  resized.observe(/** @type {HTMLElement} */ (receiver.querySelector(".half")));
  receiver.addEventListener("scroll", measure, { passive: true });
  new MutationObserver(measure).observe(deck, { attributeFilter: ["style"] });
  document.fonts.ready.then(measure);
  addEventListener("resize", measure);
  canvas.addEventListener("contextrestored", again);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) again();
  });
}
