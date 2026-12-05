/** @import { PlaybackTrack, QueueEntry } from "../contract.js" */

/**
 * The tempo of an entry of the queue or of the track on the deck, as the app sends it with each: the start, else the
 * end, to a tenth.
 * @param {QueueEntry | PlaybackTrack | null | undefined} track
 */
export function tempoOf(track) {
  const bpm = track?.tempo?.start ?? track?.tempo?.end;
  return bpm ? Math.round(bpm * 10) / 10 : null;
}
