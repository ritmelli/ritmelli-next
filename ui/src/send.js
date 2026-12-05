/** @import { Commands, Message } from "./contract.js" */

/**
 * @typedef {{ok: true, rev: number, data: unknown} | {ok: false, rev: number, error: Message}} Reply
 */

export const NO_REPLY = "send.no_reply";
const ERROR_STATUS = "send.error_status";

/**
 * @param {Response} response
 * @returns {Reply}
 */
function notJson(response) {
  if (response.ok) return { ok: true, rev: -1, data: null };
  const params = { status: String(response.status) };
  return { ok: false, rev: -1, error: { key: ERROR_STATUS, params, text: ERROR_STATUS } };
}

/**
 * @template {keyof Commands} Name
 * @param {Name} name
 * @param {Commands[Name]["args"]} args
 * @returns {Promise<Reply>}
 */
export async function send(name, args) {
  try {
    const response = await fetch(`/api/command/${name}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(args),
    });
    return await response.json().catch(() => notJson(response));
  } catch {
    return { ok: false, rev: -1, error: { key: NO_REPLY, params: {}, text: NO_REPLY } };
  }
}
