/** @import { State } from "../contract.js" */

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
