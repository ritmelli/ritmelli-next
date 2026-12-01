/** @import { Message } from "./contract.js" */
/** @typedef {Readonly<Record<string, string | number>>} Params */

const LANGS = ["en", "pt"];

const lang = navigator.languages
  .map((code) => code.slice(0, 2).toLowerCase())
  .find((code) => LANGS.includes(code)) ?? "en";
const reply = await fetch(new URL(`../texts/${lang}.json`, import.meta.url));
/** @type {Readonly<Record<string, string>>} */
const texts = await reply.json();
document.documentElement.lang = lang;

/**
 * @param {string} text
 * @param {Params} params
 */
function fill(text, params) {
  return text.replace(/\{(\w+)\}/g, (whole, name) => (Object.hasOwn(params, name) ? String(params[name]) : whole));
}

/**
 * @param {string} key
 * @param {Params} [params]
 */
export function t(key, params = {}) {
  return fill(Object.hasOwn(texts, key) ? texts[key] : key, params);
}

/**
 * @param {Message} error
 * @returns {string}
 */
export function said(error) {
  if (!Object.hasOwn(texts, error.key)) return error.text;
  const params = Object.entries(error.params).map(([name, value]) => [
    name,
    typeof value === "string" ? value : said(value),
  ]);
  return fill(texts[error.key], Object.fromEntries(params));
}
