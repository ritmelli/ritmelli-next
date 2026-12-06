/** @import { State } from "../contract.js" */

const SAME_SPEED = 0.0005;
const decimal = new Intl.NumberFormat(document.documentElement.lang, {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});
const NO_BPM = decimal.format(10).replace(/\d/g, "-");

/**
 * A tempo as the decks write it: to a tenth in the language of the page, or dashes in place of the digits for none.
 * @param {number | null} bpm
 */
export function bpmText(bpm) {
  return bpm ? decimal.format(bpm) : NO_BPM;
}

/**
 * How far a deck plays from the speed of its track, as the decks write it: the sign and the percent to a tenth, or
 * nothing under 0.05 %.
 * @param {number} shift the speed minus 1
 */
export function speedText(shift) {
  return Math.abs(shift) < SAME_SPEED ? "" : `${shift > 0 ? "+" : "-"}${decimal.format(Math.abs(shift * 100))}%`;
}

/**
 * The tempo of a track, for the queue and the deck: the one of its record on the shelf, else the one the autoplay
 * measured for its video; the start, else the end, to a tenth.
 * @param {State} state
 * @param {string} ref
 */
export function tempoOf(state, ref) {
  const record = state.library?.shelf.find((each) => ref === `shelf:${each.id}` || ref === `youtube:${each.youtube_id}`);
  const video = record?.youtube_id ? `youtube:${record.youtube_id}` : ref;
  const measured = state.autoplay?.analyzed?.find((each) => each.ref === video)?.tempo;
  const tempo = record?.tempo ?? measured;
  const bpm = tempo?.start ?? tempo?.end;
  return bpm ? Math.round(bpm * 10) / 10 : null;
}
