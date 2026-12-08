const LOAD = performance.timeOrigin;
/** @type {Array<{key: string, close: () => void}>} */
const stack = [];

history.replaceState({ load: LOAD }, "");
addEventListener("popstate", (event) => {
  const foreign = Boolean(event.state && event.state.load !== LOAD);
  const depth = foreign ? 0 : (event.state?.depth ?? 0);
  if (depth > stack.length) {
    history.back();
    return;
  }
  for (const layer of stack.splice(depth).reverse()) layer.close();
  if (foreign) history.back();
});

/**
 * Holds a history entry while an overlay stays open, so the browser or Android back button closes it before leaving
 * the page, as v0.7.0 did for search results under 900 px and the phone stage.
 * @param {string} key
 * @param {() => void} close
 */
export function pushBack(key, close) {
  if (stack.some((each) => each.key === key)) return;
  stack.push({ key, close });
  history.pushState({ load: LOAD, depth: stack.length }, "");
}

/** @param {string} key */
export function popBack(key) {
  if (stack.at(-1)?.key !== key) return;
  stack.pop();
  history.back();
}
