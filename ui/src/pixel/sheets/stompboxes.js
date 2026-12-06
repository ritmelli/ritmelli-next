/**
 * The stompboxes of the voice effects on the desk, in the pixel art of v0.7.0, each one over its button: the enamel of
 * its look, with the outline, the bevel, the wall at its foot and its hard shadow; the four brass screws; the icon of
 * its look, drawn by hand cell by cell in cream and gold with a dark outline, on enamel with no speckle; the red LED,
 * lit while its effect is on; its name in cream, in letters 3 cells wide and 7 high, on up to three lines, on a plate
 * in the tone of the enamel; and the nickel footswitch, whose cap goes 1 px down while the stompbox is pressed.
 * The button stays under the canvases, with the click, the focus, the state and the text: the piece.css hides the
 * canvases where the desk has no room for them, and elsewhere makes the button transparent once the canvas has
 * data-drawn. The sheet reads the name from the text of the button, lit from its aria-pressed, and the enamel and the
 * icon from the look of its effect in effects(). An icon with no drawing here gets the generic one.
 * The sheet writes a name, a voice or the text of the display only when its letters hold each letter of it, and gives
 * the button, the voice or the display data-drawn when it writes it, so the piece.css shows the real text of one it
 * did not write.
 * Every stompbox but the voice changer pedal is ROWS rows high, the 222 px of the stompbox of v0.7.0 with its icon and
 * its footswitch: the sheet puts them in --rows, and where the canvas shows, the piece.css sets the minimum height from
 * them. The icon, the name, the LED and the footswitch sit at the rows of v0.7.0, from the top. The shadow of v0.7.0
 * fell below its 222 px, so here the wall and the lower screws sit two rows higher. A taller stompbox has more enamel
 * under the footswitch.
 * The footswitch is in the grid of 1 px, as v0.7.0 drew it over its cells of 2 px: a canvas of its own, after the
 * canvas of the stompbox in the button, one pixel to a px of the desk, or, where the scale of the desk would show a
 * pixel on part of a screen px, at whole screen px, as v0.7.0 did (see onScreen()). The sheet puts it under the LED
 * each time the engine paints the stompbox and when the window changes size, so it moves with the cells and comes back
 * when the browser gives the canvases back blank.
 * Its cap goes down from the press until the release, and for PRESS_MS at least, so a quick tap still shows it.
 * The voice changer pedal fills the box the piece.css gives it, as in v0.7.0, with the same wall, screws, LED and
 * footswitch, at the rows of v0.7.0 from the top, and its wall and its lower screws two rows higher, as on the other
 * stompboxes. Its enamel sits in a gold frame of FRAME cells. Over it go the head with the two faces, a canvas of its
 * own in the grid of 1 px, as the footswitch; its name on one line; the dark glass of the display, lit amber while the
 * pedal is on, with what the display of the piece shows (see display()); and under it the names of its two voices,
 * with the LED between them. The chosen voice is in cream and the other in mauve, and the one under the mouse has an
 * amber frame. Its voices stay over the art, transparent, with the click, and a voice with the keyboard focus has the
 * focus ring of the page. Its display stays over the art too, transparent, and a click on it goes through to the pedal.
 * SAY SOMETHING blinks every BLINK_MS while the page and the art show, and stays lit with reduced motion.
 * An effect with no look keeps its button as it is.
 * dress(root, effects) draws on the desk only, and again when a stompbox turns on or off, the list of effects changes,
 * what the pedal shows changes, or the window changes the number of screen px in a cell.
 * The canvas holds no cell past the button, so a stompbox leaves its last column and its last two rows to its shadow.
 * Where a cell is not a whole number of screen px, as on the desk scaled to 0.75, the sheet paints the stompbox at
 * screen px on a canvas of its own, which shows in place of the canvas of the engine, as v0.7.0 did (see
 * screenImage()): a letter then shows with the same px in every stompbox. From NATIVE_FROM to NATIVE_UNDER screen px to
 * a px of the desk, as in a maximized window 1920 px wide, the icon, the LED, the names, the voices and what the display
 * shows are drawn at 2 screen px a cell, as on the desk at a scale of 1.
 */

import { CELL, OUTLINE, dot, paint, rgb, scale } from "../engine.js";
import { covers } from "../letters.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @import { VoiceVoiceEffectOption } from "../../contract.js" */
/** @typedef {readonly number[]} Tone */
/** @typedef {[text: string, x: number, top: number]} Line */
/** @typedef {[x: number, y: number, width: number, height: number]} Box */
/**
 * Letters: each one rows of # and dots, cap rows high; an accented capital has ACCENT rows more over it.
 * @typedef {{glyphs: Readonly<Record<string, readonly string[]>>, cap: number}} Face
 */
/**
 * What the voice changer pedal shows: the step and the text of the display of the piece, the blocks of its bar and the
 * lit ones, and out while SAY SOMETHING blinks off; its voices in order, each with whether it is chosen; and the voice
 * under the mouse.
 * @typedef {{step: string, text: string, blocks: number, lit: number, out: boolean, voices: [voice: string,
 *   chosen: boolean][], hovered: string}} Shown
 */
/**
 * A drawing in pixels: each letter of a row is the color of the palette at its place in the alphabet, a for the
 * first, and a dot is no color.
 * @typedef {{palette: readonly string[], rows: readonly string[]}} Drawing
 */
/** @typedef {ReturnType<typeof footswitch>} Footswitch */
/** @typedef {ReturnType<typeof fine>} Faces */
/** @typedef {ReturnType<typeof screenCanvas>} Screen */
/** @typedef {{x: number, top: number, rows: readonly string[], accent: boolean}} Glyph */
/**
 * A text that the paint at screen px sets over the cells glyph by glyph: each # in color and each + in second, cut at
 * the cells from and to, on plate, or on no plate when it is 0, and in an amber frame when framed.
 * @typedef {{glyphs: Glyph[], color: number, second: number, plate: number, from: number, to: number,
 *   framed: boolean}} Text
 */
/**
 * The brush of a stompbox. Where a cell is not a whole number of screen px, the paint at screen px takes each text from
 * texts, with only its plate in the cells, or, from NATIVE_FROM to NATIVE_UNDER, each piece drawn apart in natives.
 * @typedef {Brush & {texts?: Text[], natives?: {brush: Brush, box: Box}[]}} Board
 */

const PEDAL = "voice-changer";
const ROWS = 111;
const ICON_TOP = 7;
const ICON_BOTTOM = 40;
const FACES_TOP = 8;
const FACES_BOTTOM = 39;
const TITLE_TOP = 47;
const DISPLAY_TOP = 58;
const DISPLAY_WIDTH = 60;
const DISPLAY_HEIGHT = 16;
const PEDAL_LED_TOP = 79;
const VOICE_TOP = 80;
const PEDAL_FOOT_TOP = 93;
const FRAME = 3;
const BLINK_MS = 520;
/** The share of cream in the enamel, for the mauve of the voice not chosen. */
const MAUVE = 0.55;
/** @type {Readonly<Record<number, number>>} */
const NAME_TOP = { 1: 51, 2: 46, 3: 41 };
const LED_TOP = 70;
const FOOT_TOP = 85;
const FOOT = 36;
const PRESS_MS = 90;
const WALL_ROWS = 4;
const CAP = 7;
const ACCENT = 3;
/** @type {Readonly<Record<number, number>>} */
const PITCH = { 1: 0, 2: 13, 3: 9 };
const OUTLINE_TONE = [26, 11, 4];
const CREAM_TONE = [248, 236, 208];
const CREAM = rgbOf(CREAM_TONE);
const FELT_SHADOW = rgb(12, 5, 2, 128);
/** The gold frame of the pedal, from its outer cell in: lit on the top and the left, else in shadow. */
const GOLD_LIGHT = [rgb(255, 240, 154), rgb(242, 193, 74), rgb(181, 132, 31)];
const GOLD_SHADOW = [rgb(128, 92, 22), rgb(181, 132, 31), rgb(242, 193, 74)];
const GLASS = rgb(26, 13, 5);
const GLASS_EDGE = rgb(6, 3, 1);
const GLASS_LIT = rgb(67, 28, 8);
const AMBER = rgb(255, 178, 46);
const AMBER_OFF = rgb(150, 88, 30);
const AMBER_EMPTY = rgb(110, 58, 18);
/** The light that the rim of the recess under the display mixes into the enamel. */
const RECESS = [255, 240, 220];
const SCREW = ["abc", "bxd", "cdd"];
/** @type {Readonly<Record<string, number>>} */
const BRASS = {
  a: rgb(255, 236, 170),
  b: rgb(230, 190, 96),
  c: rgb(182, 132, 48),
  d: rgb(112, 72, 24),
  x: rgb(70, 42, 14),
};
const SCREW_SHADOW = rgb(26, 11, 4, 89);
const LED_ON = {
  rim: rgb(168, 32, 15),
  body: rgb(255, 74, 28),
  shine: rgb(255, 230, 176),
  halo: rgb(255, 176, 112),
  shade: rgb(228, 70, 24),
  glow: rgb(255, 96, 52),
};
const LED_OFF = [rgb(150, 104, 96), rgb(84, 26, 22), rgb(64, 18, 15), rgb(42, 11, 9), rgb(104, 44, 38)];
const SIDES = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const FINE_CANVAS = "position: absolute; pointer-events: none; image-rendering: pixelated";
const ROUNDING = 1e-6;
const SMALL_UNDER = 0.875;
const SMALL_STEP = 0.75;
const SLACK_MOST = 16;
const LAYOUT_STEPS = 64;
const NATIVE_FROM = 0.875;
const NATIVE_UNDER = 1.25;
const TIE = 1e-3;
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

/**
 * The icon of each look, by its name, centered on the rows from ICON_TOP to ICON_BOTTOM, or from ICON_TOP down when it
 * is taller.
 * @type {Readonly<Record<string, Drawing>>}
 */
const ICONS = {
  "radio-set": { palette: ["#1A0B04", "#754D1C", "#D9A942", "#EED26C"], rows: ["..............................aaa.....", ".............................addca....", ".............................accba....", ".............................aacaa....", "..............................aca.....", "..............................aca.....", "..............................aca.....", "...aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...", "..adddddddddddddddddddddddddddddddda..", ".adccccccccccccccccccccccccccccccccda.", "adccbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbccda", "adcbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbdcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbadcadcadcadcadcadcadcadcadcaddcba", "adcbbddddddddddddddddddddddddddddddcba", "adccddddddddddddddddddddddddddddddccba", "abcccccccaadccccccccccccccccaadcccccba", ".abccccccddcccccccccccccccccddcccccba.", "..abbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbba..", "...aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..."] },
  megaphone: { palette: ["#1A0B04", "#754D1C", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: [".........................a...", "........................aea..", ".....................aaaedea.", "...................aafcaedba.", "................aaaffcaedbbba", "..............aafffffcaedbbba", "...........aaafffffffcaedbbba", "..........affffffffffcaebbbba", "........aafffffffffffcaebbbba", ".....aaaeeaffffffffffcaebbbba", ".aaaaccaebaffffffffffcaebbbba", "aeeeeacaebaffffffffffcaebbbba", "aeddbacaebaffffffffffcaebbbba", "aeddbacaebaffffffffffcaebbbba", "aeddbacaebaffffffffffcaebbbba", "aeddbacaebaffffffffffcaebbbba", "abbbbacaebaffffffffffcaebbbba", ".aaaaacaebaffffffffffcaebbbba", "......aabbaffffffffffcaebbbba", "........aaaccffffffffcaebbbba", "........aeeaaccffffffcaebbbba", "........aedeaaaccffffcaeddbba", ".......aeddba..aaccffcaedbbba", ".......aeddba....aacccaddbbba", ".......abbbba......aaccaddda.", "........aaaa.........aaabdba.", "........................aba..", ".........................a..."] },
  microphone: { palette: ["#1A0B04", "#754D1C", "#B98D4E", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: [".......aaaaaa.......", "......agggggda......", ".....agggggggda.....", "....adddddddddda....", "...adccccccccccda...", "...agggggggggggda...", ".aaagdddddddddddaaa.", "affadccccccccccdaffa", "afbagggggggggggdafba", "afbagdddddddddddafba", "afbadccccccccccdafba", "afbagggggggggggdafba", "afbaddddddddddddafba", "afbaaccccccccccaafba", "abba.adggggggda.abba", ".aaaaaaddddddaaaaaa.", "affffffaaaaaaffffffa", "abbbbbbffaaffbbbbbba", ".aaaaaaaaffaaaaaaaa.", "........afba........", "........afba........", "........afba........", "........afba........", "........abba........", ".....aaaaaaaaaa.....", "...aaffffffffffaa...", "..affeeeeeeeeeeffa..", ".afeeeeeeeeeeeeeefa.", "..abbeeeeeeeeeebba..", "...aabbbbbbbbbbaa...", ".....aaaaaaaaaa....."] },
  spiral: { palette: ["#1A0B04", "#CFB884", "#F4ECBC"], rows: ["..............aaaa.................", "...........aaacccba................", ".........aacccbbbba................", "........accbbbaaaa.................", ".......acbbaaa.....................", "......acbaa...aaaa.........aa......", ".....acba...aacccba.......abba.....", "....acba...accbbbba........aa......", "...acba...acbbaaaa.................", "..acba...acbaa.........aa..........", "..acba..acba...aaa....abba.........", ".acba..acba...accba....aa..........", ".acba.acba...acbbba................", ".acba.acba..acbaaa.................", "acba.acba..acba....................", "acba.acba.acba..aaa................", "acba.acba.acba.accba..aa...aa...aa.", "acba.acba.acba.accba.acba.acba.acba", "acba.acba.acba.abbba.acba.acba.acba", "acba.acba.abba..aaa..acba.acba.acba", "abba.abba..abba.....acba..acba.acba", ".acba.abba..abbaaaaacba..acba.acba.", ".acba.abba...abcccccba...acba.acba.", ".abba..abba...abbbbba...acba..acba.", "..abba..abba...aaaaa...acba..acba..", "..abba...abbaa.......aacba...acba..", "...abba...abbbaaaaaaaccba...acba...", "....abba...abbcccccccbba...acba....", ".....abba...aabbbbbbbaa...acba.....", "......abbaa...aaaaaaa...aacba......", ".......abbbaaa.......aaaccba.......", "........abbccbaaaaaaacccbba........", ".........aabbbcccccccbbbaa.........", "...........aaabbbbbbbaaa...........", "..............aaaaaaa.............."] },
  toilet: { palette: ["#1A0B04", "#CFB884", "#D9A942", "#F4ECBC"], rows: ["...............aaaaaaaaaaa..", "..............addddddddddba.", ".............abdddddddddddba", "..............abbbbbbbbbbba.", "...............aaaaaaaaaaa..", "..............addddbbddddba.", "..............adddbccddddba.", "..............adddbccddddba.", "..............addddddddddba.", "..............addddddddddba.", "..............addddddddddba.", "..............abbbbbbbbddba.", "..aaaaaaaaaaaaaaaaaaaaabdba.", ".addddddddddddddddddddbabba.", "abdddddddddddddddddddddbaa..", ".abbbbbbbbbbbbbbbbbbbbbaba..", "abaaaaaaaaaaaaaaaaaaaaadba..", ".adddddddddddddddddddddba...", ".abddddddddddddddddddddba...", "..abbddddddddddddddddbba....", "...aabbddddddddddddbbaa.....", ".....aabbbbbbbbbbbbaa.......", ".......aaaaaaaaaaaa.........", "......adddddddddddba........", "......abbbbbbbbbbbba........", "......aaaaaaaaaaaaaa........", ".....adddddddddddddba.......", "....abddddddddddddddba......", ".....abbbbbbbbbbbbbba.......", "......aaaaaaaaaaaaaa........"] },
  cathedral: { palette: ["#1A0B04", "#754D1C", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: ["...............aa..............", "..............affa.............", ".............aaffaa............", "............affffffa...........", ".............aaffaa............", "..............affa.............", "..............affa.............", ".............aeeeea............", "............aeddddea...........", "............aeddddba...........", "....aa.....aebbbbbbba....aa....", "...aeea.....aaaaaaaa....aeea...", "..aeddea...afffccffca..aeddea..", ".aeddddea..affcaacfca.aeddddea.", ".aeddddba..afcaaaafca.aeddddba.", "aebbbbbbba.afcaeeafcaaebbbbbbba", ".aaaaaaaa..afcaaaafca.aaaaaaaa.", "afffffffca.affcaaffcaafffffffca", "afffffffca.afffffffcaafffffffca", "afffccffcaaafffffffcaafffccffca", "affcaacfcacafffffffcaaffcaacfca", "afcaaaafcacafffffffcaafcaaaafca", "afcaaaafcacaffccccfcaafcaaaafca", "afcaaaafcacafcaaaafcaafcaaaafca", "afcaaaafcacafcaaaaccaafcaaaafca", "afcaaaafcacacaaaaaacaafcaaaafca", "afffffffcacacaaaaaacaafffffffca", "afffffffcacacaaaaaacaafffffffca", "afffffffcacacaaaaaacaafffffffca", "afffffffcacacaaaaaacaafffffffca", "afffffffcacacaaaaaacaafffffffca", "accccccccacacaaaaaacaacccccccca", ".aaaaaaaa.a.a......a..aaaaaaaa."] },
  robot: { palette: ["#1A0B04", "#754D1C", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: ["................aaaa................", "...............aeeeea...............", "...............aeddba...............", "..............aedbbdda..............", "...............abaaba...............", "................aeea................", "........aaaaaaaaaaaaaaaaaaaa........", ".......afffffffffffffffffffca.......", "......afffffffffffffffffffffca......", ".....afffffcccffffffffcccffffca.....", ".....affffcaaacffffffcaaacfffca.....", "..aaaafffcaaaaacffffcaaaaacffcaaaa..", ".aeeeaffcaacccaacffcaacccaacfcaeeea.", "aeddbafcaacffccaafcaacffccaafcaeddea", "aeddbafcaacfcccaafcaacfcccaafcaeddba", "aeddbafcaacccccaafcaacccccaafcaeddba", "aeddbaffcaacccaafffcaacccaaffcaeddba", "aeddbafffcaaaaafffffcaaaaafffcaeddba", "aeddbaffffcaaafffffffcaaaffffcaeddba", "abddbafffffccccccccccccccffffcaeddba", ".abbbaffffcaaaaaaaaaaaaaaffffcabbba.", "..aaaaffffcaaccaccaccaccaffffcaaaa..", ".....affffcaaccaccaccaccaffffca.....", ".....affffcaaaaaaaaaaaaaaffffca.....", ".....acffffffffffffffffffffffca.....", "......acfffffffccccccfffffffca......", ".......acccccccaaaaaaccccccca.......", "........aaaaaaaeeeeeeaaaaaaa........", ".............aeddddddea.............", ".............abddddddba.............", "..............abbbbbba..............", "...............aaaaaa..............."] },
  head: { palette: ["#1A0B04", "#754D1C", "#B98D4E", "#CFB884", "#EED26C", "#F4ECBC"], rows: ["..........aaaaa....................", ".......aaafffffaaa.................", ".....aaffffffffffda................", "....afffffffffffffda...............", "...afffffffffffffffda..............", "..afffffffffffffffffda.............", ".affffffffffffdddddffda............", ".afffffffffffdcccccffda............", ".afffffffffffffffddfffda...........", ".affffffffffffffdaafffda.....aa....", "afffffffdfffffffdaafffda....aeea...", "affffffdddfffffffffffffda..aaaeea..", "afffffdddddfffffffffffffdaaeeaaea..", "affffdddccdffffffffffffddaaaeeaeea.", "affffdddcddfffffffffffdaaeeabbaaea.", ".afffdddcddffffffffffdddabbaaeaaea.", ".affffdddcffffffffffdaaa.aeeaeeaeea", ".afffffddfffffffffffda...aebaebaeba", "..afffffffffffffffffda...aebaebaeba", "..afffffffffffffffffdaaa.aebaebaeba", "..affffffffffffffffffffdaebaaeaaea.", "..affffffffffffffffffffdabbaebaaea.", "..affffffffffffffffffffdaaaaebaeea.", "..affffffffffffffffffdda..aebaaea..", "..affffffffffffddddddaa....aaaeba..", "..afffffffffffdaaaaaa.......aeba...", "..afffffffffffda.............aa....", "..afffffffffffda...................", "..adddddddddddda...................", "...aaaaaaaaaaaa...................."] },
  squirrel: { palette: ["#1A0B04", "#754D1C", "#B98D4E", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: ["..................a...a.........", "..........a.....aagaaagaaa......", ".........ada...agggggggggda.....", ".........ada..agggggggggggda....", "........aggda.aggggggggggggda...", ".......aaddda.agggggggggggggda..", "....aaagdaaa..agggggggggggggda..", "...agggggggda.agggggdddddggggda.", "..agggddggggdaaggggdcccccdgggda.", ".agggdaagggggdagggdccggdccdggda.", ".agggdaagggggdaggdccggggdccgggda", "addggggggggggdadgdcggggggdcgggda", ".aaggggggggggdaadccggggggdccggda", ".adddddgggggdagdadgggggggdccggda", "..abbbbggdddagggdagggggggdcgggda", "..abbbbddaaaggggdadgggggdccgggda", "..affffaaggggggggdagggddccggggda", ".afeeeefaggggggggdaggdcccgggggda", ".abeeeebaggggggggdadgggggggggda.", "..abeebaggggggggggdagggggggggda.", "...abbaggggggggggdaggggggggggda.", "....aagggggggggggdagggggggggda..", ".....adggdddddddddagggggggggda..", "......addaaaaaaaaadggggggggda...", ".......aaggggggggaadggggggda....", "......agggggggggggdaddgddda.....", ".....adggggggggggggdaadaaa......", "......addggggggggdda..a.........", ".......aaddddddddaa.............", ".........aaaaaaaa..............."] },
  demon: { palette: ["#1A0B04", "#754D1C", "#B98D4E", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: ["...aaa.................aaa....", "..afffa...............afffa...", "..afeba...............afeba...", "..afeba...............afeba...", "..afeba...............afeba...", "..aeeba...............afeba...", "...aeefa....aaaaaa...afeba....", "...abeefa.aaggggggaaafeeba....", "....abeefagggggggggdabeba.....", ".....abbagggggggggggdaba......", ".a....aagggggggggggggda.....a.", "agaa..agggggggggggggggda..aada", ".agda.agddggggggggggddda.agda.", ".adgdagdaaddggggggddaagdaggda.", "..agdagggdaaddggddaagggdagda..", "..addagggdddaagdaadddggdada...", "...adaggdaaddggggddaaggdada...", "....aaggdaaffgggdffaaggdaa....", ".....agggggggggggggggggda.....", ".....aggggggggddgggggggda.....", ".....agggggggdccgggggggda.....", "......agdggggggggggggdda......", "......adaddddddddddddada......", ".......adaaaaaaaaaaaada.......", "........adagaaaaaagada........", ".........adgaaaaaagda.........", "..........aagggggdaa..........", "...........adggggda...........", "............adggda............", ".............adda.............", "..............aa.............."] },
  "blown-speaker": { palette: ["#1A0B04", "#754D1C", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: ["............................aa...", ".....................a.....adda..", "...aa.........aa....aea....adda..", "..accaaa.....aeea..aedea....aa...", "..accaccaa...addea.aedba...aa....", ".acafcafffaa..aedeaeddbaaaaeea...", ".acafcafffffaaabddedddbaeeeba....", "..aafcafffffffaabbbbbbbedddba....", "..aafcafffffffffaaaaaaabddba.....", ".aaafcacfffffffffcafffcabdba.....", "acaaffcafffffffffcaffffcaedeaaaa.", "acaaffcafffffffffcaffffcaeddeeeea", "acaaffcafffffffffcaffffcaedddbba.", "acaaffcafffffffffcaffffcaeddbaa..", "acaaffcafffffffffcaffffcaedba....", "acaaffcafffffffffcaffffcaedba....", "acaaffcafffffffffcaffffcaeddea...", ".aaafcafffffffffccaccccaeddddea..", "..aafcafffffffccaaaaaaaedbbbbbea.", "..aafcafffffccaaeeeeeeedbaaaaaa..", ".acafcafffccaaeeaedddbddba.......", ".acafcafccaaaaaaaeddbabdba.......", "..afcaccaa..a...aedba.abdda...aa.", "..accaaa........abdba..abba..adda", "...aa............aba....aa...adda", "..................a...........aa."] },
  alien: { palette: ["#1A0B04", "#754D1C", "#CFB884", "#D9A942", "#EED26C", "#F4ECBC"], rows: ["..aa................aa..", ".aeea..............aeea.", "aeddea............aeddea", "aeddba............aeddba", "abddbaa..........aabddba", ".abbaeeaaaaaaaaaaeeabba.", "..aa.aaffffffffffaa.aa..", "....afffffffffffffca....", "...afffffffffffffffca...", "..afffffffffffffffffca..", ".afffffffffffffffffffca.", ".afffffffffffffffffffca.", "afffffffffffffffffffffca", "afccccccffffffffccccccca", "acaaaaaacffffffcaaaaaaca", "accaaffaacffffcaaaffafca", "accaaaaaaacffcaaaaaaafca", ".acaaaaaaaafcaaaaaaafca.", ".accaaaaaaafcaaaaaaafca.", "..accaaaaaafcaaaaaafca..", "...accaaaaafcaaaaafca...", "....afcaaaafcaaaafca....", "....acffffffffffffca....", ".....afffffffffffca.....", ".....afffffffffffca.....", "......afffffffffca......", "......acfffffffca.......", ".......acffffffca.......", "........acccccca........", ".........aaaaaa........."] },
};
/** @type {Drawing} */
const GENERIC = { palette: ["#1A0B04", "#CFB884", "#F4ECBC"], rows: ["...........aaa...........", "..........accba..........", "..........accba..........", "..........accba..........", "..........accba..........", "..........accba..........", "......aaa.accba..........", ".....accbaaccba..........", ".....accbaaccba.aaa......", ".....accbaaccbaaccba.....", ".....accbaaccbaaccba.....", ".....accbaaccbaaccba.....", ".aaa.accbaaccbaaccba.....", "accbaaccbaaccbaaccba.....", "accbaaccbaaccbaaccba.aaa.", "accbaaccbaaccbaaccbaaccba", "accbaaccbaaccbaaccbaaccba", "accbaaccbaaccbaaccbaaccba", "accbaaccbaaccbaaccbaaccba", "accbaaccbaaccbaaccbaaccba", "accbaaccbaaccbaaccbaaccba", "abbbaabbbaabbbaabbbaabbba", ".aaa..aaa..aaa..aaa..aaa."] };
/**
 * The head with the two faces of the voice changer pedal, in the grid of 1 px, over the cells of its box.
 * @type {Drawing}
 */
const TWO_FACES = { palette: ["#1A0B04", "#51203E", "#7E3B4A", "#A65A34", "#C8987A", "#E2CB9C", "#E39A50", "#E8C69C", "#F7DCB6", "#F8D44A", "#FAD087", "#FFF6C4"], rows: ["............................aaaaaaaaaaa..........................................", ".........................aaakkkkkkkkkkkaaaa......................................", ".......................aaggkbbgggggggggkkkkaa........aa..........................", "......................aggbbbbbbbbbbbbbbggbbkgaa.....akka.........................", "....................aagbbbbbbbbbbbbbbbbbbbbbbgga...akkgga........................", "...................aggbbbbbbbbbbbbbbbbbbbbbbbbbga..agggda........................", "..................agbbbbbbbbbbbbbbbbbbbbbbbbbbbbga..agda.........................", ".................agbbbbbbbbbbbbbbbbbbbbbbbbbbbkbkga..aa..........................", ".................agbbbbbbbbbbbbbbbbbbbbbbbbbkkgkgba..............................", "................agbbbbbbbbbbbbbbbbbbbbbbbbkkggagaba..............................", "...............agbbbbbbbbbbbbbbbbbbbbbbkkkggaaaaha...............................", "...............agbbbbbbbbbbbbbbbbbbbbkkgggaaaaiiha...............................", "...............agbbbbbbbbbbbbbbbbbbbkggaaaaaiiiiha...............................", "..............agbbbbbbbbbbbbbbbbbbkkgaaaaaiiiiiiha...............................", "......cc......agbbbbbbbbbbbbbbbbkkggaaaiiiiiiiiiha...............................", "..............agbbbbbbbbbbbbbbkkggaaaiiiiiiiiiiiha...................aaa.........", "...........cc.agbbbbbbbbbbbbkkggaaaaiiiiiiiiiiiiiha.................alffa........", "...........c..agbbbbbbbbbbbkggaaaaiiiiiiiiiiiiiiiha.................allffa.......", "...........c..abbbbbbbbbbbkgaaaaiiiiiiiiiiiiiiiiiha.................alllfa.......", "...........c..abbbbbbbbbbkgaaaiiiiiiiiiiiiiiiiiiiha..................alllfa......", "..........c....abbbbbbbbdgaaiiiiiiiiiiiiieeeeiiiiha...................alllfa.....", "..........c....abbbbbbbddaaiiiiiiiiiiiiieiiiiiiiiha.............aa.....alllfa....", "..........c.....abbbbbddaaiiiiiiiiiiiiaiiiiiiiiiiha............alfa.....allfa....", "..........c......abbbddaaiiiiiiiiiiiiiiaaaaaaiiiiiha..........alllfa....alllfa...", "..........c......abbbdaiiiiiiiiiiiiiiiiialaaaaiiiiha...........alllfa....allfa...", ".jj.......c.......abaaiiiiiiiiiiiiiiiiiiiaaaiiiiiiha............alllfa....allfa..", ".jj.......c........aiiiiiiiiiiiiiiiiiiiiiieeiiiiiiiha............allfa....allfa..", ".........c.........aiiiiiaiiiiiiiiiiiiiiiiiiiiiiiiiha.....aaa....alllfa...alllfa.", ".........c........aaaaaaaiiiiiiiiiiiiiiiiiiiiiiiiiiiha...allfa....allfa....allfa.", ".j.......c.......aaaaalaiiiiiiiiiiiiiiiiiiiiiiiiiiiiha...alllfa....allfa...allfa.", "jjjccccccc.......aiiaaaiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha...allfa....allfa....allfa", ".j.......c......aiiieeiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha....allfa...allla....allfa", ".........c......aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiieeha....allfa....allfa...allfa", ".........c......aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiihaa......allfa...allfa...allfa", "..........c....aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha........allfa...allfa...allfa", "..........c....aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha........allfa...allfa...allfa", "..........c...aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha.........allla...allla....alla", "..........c...aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiieea..........alla....alla....alla", ".j........c...aheeiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha..........alla....alla....alla", "jjj.......c....aaiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha.........allla...allla....alla", ".j........c.....aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha..........allfa...allfa...allfa", "..........c.....aiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha..........allfa...allfa...allfa", "...........c....aeeiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha..........allfa...allfa...allfa", ".jj........c....ahiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiha.........allfa....allfa...allfa", ".jj........c.....aiiiiiiiiiiiiiiiiiiiiiiiiiiihhha..........allfa...allla....allfa", "...........c....aiiiiiiiiiiiiiiiiiiiiiiihhhhhaaa..........allfa....allfa....allfa", "...........c....aiiiiiiiiiiiiiiiiiieeeeeaaaaa............alllfa....allfa...allfa.", "...jj.......c...aiiiiiiiiiiiiiiiiiiieeaa................alllfa....allfa....allfa.", "...jj.......c...ahiiiiiiiiiiiiiiiiiiiha.................allfa....alllfa...alllfa.", ".............c...ahhhhiiiiiiiiiiiiiiiha..................aaa.....allfa....allfa..", ".............c....aaaaeeeeeeiiiiiiiiiha.........................alllfa....allfa..", ".....jj.......c.......aeeehhiiiiiiiiiha........................alllfa....allfa...", ".....jj.......cc.......ahhhhiiiiiiiiiha.......................alllfa....alllfa...", "........j......c.......aiiiiiiiiiiiiiha.......................allfa.....allfa....", ".......jjj......c......aiiiiiiiiiiiiiiha......................alfa.....alllfa....", "........j..j.....c.....aiiiiiiiiiiiiiiha.......................aa.....alllfa.....", "..........jjj.jj.......aiiiiiiiiiiiiiiha.............................alllfa......", "...........j..jj.......aiiiiiiiiiiiiiiiha...........................alllfa.......", "......................aiiiiiiiiiiiiiiiiiha.........................alllffa.......", "......................aiiiiiiiiiiiiiiiiiiha.......................alllffa........", "......................aiiiiiiiiiiiiiiiiiiiia......................allffa.........", ".......................aaaaaaaaaaaaaaaaaaaa.......................alfaa..........", "...................................................................aa............"] };
/**
 * The head with the two faces drawn by hand in v0.7.0 for a screen that shows a pixel of the grid of 1 px on under
 * SMALL_UNDER screen px, as the desk scaled to 0.75 in a window 1440 px wide, or on a whole multiple of SMALL_STEP.
 * @type {Drawing}
 */
const SMALL_FACES = { palette: ["#FAD087", "#A65A34", "#E39A50", "#51203E", "#1A0B04", "#F7DCB6", "#E8C69C", "#C8987A", "#E2CB9C", "#FFF6C4", "#F8D44A", "#7E3B4A"], rows: [".......................eeee..................................", "...................eeeeaaaaeeeee.............................", ".................eecaaaccccaaaaaee......e....................", "................eccddddddddccccdacee...eae...................", "...............ecdddddddddddddddddcce.eacbe..................", "..............ecddddddddddddddddddddae.ebe...................", ".............ecdddddddddddddddddddaacce.e....................", "............ecddddddddddddddddddaaccede......................", "............ecddddddddddddddddaacceege.......................", "...........ecdddddddddddddddaacceeffge.......................", "...........ecdddddddddddddaacceeffffge.......................", ".....l.....ecdddddddddddaacceeffffffge.......................", ".........lecdddddddddddacceeffffffffge..............ee.......", ".........lecdddddddddaaceeffffffffffge.............ejie......", "........l..eddddddddaccefffffffffffffge............ejjie.....", "........l..edddddddaceeffffffffhhhfffge.............ejjie....", "........l..edddddbbceffffffffffffffffge.........ee...ejjie...", "........l...edddbbbefffffffffefffffffge........ejie...ejje...", ".......l....edddbeefffffffffffeeeeeffge........ejjie..ejjie..", ".kk....l.....eddeffffffffffffffejeefffge........ejje...ejje..", ".kk....l......eeffffffffffffffffhhffffge.........ejie...ejie.", ".......l......effffefffffffffffffffffffge...ee...ejjie..ejje.", ".k.....l.....eeeeeeffffffffffffffffffffge..ejie...ejje..ejje.", "kkklllll.....eeejeffffffffffffffffffffffge.ejjie..ejje...ejie", ".k.....l....effhhfffffffffffffffffffffffge..ejje...ejie..ejie", ".......l....efffffffffffffffffffffffffhge....ejie..ejje..ejje", ".......l...efffffffffffffffffffffffffgee.....ejje..ejje..ejje", ".......l...efffffffffffffffffffffffffge......ejje..ejje..ejje", ".k.....l..efffffffffffffffffffffffffhhe......ejje..ejje..ejje", "kkk.....l.egghfffffffffffffffffffffffge......ejje..ejje..ejje", ".k......l..eeffffffffffffffffffffffffge......ejje..ejje..ejje", "........l..egfffffffffffffffffffffffge.......ejje..ejje..ejje", "........l...ehhfffffffffffffffffffffge.......ejie..ejje..ejje", ".kk.....l...efffffffffffffffffffffffge......ejjie..ejie..ejje", ".kk.....l...efffffffffffffffffgggggge.......ejje...ejie..ejie", ".........l..efffffffffffffhhhheeeeee.......ejje...ejje...ejie", "..kk.....l..egffffffffffffffhe............ejjie...ejie..ejje.", "..kk.....ll..egggfffffffffffge.............eie...ejje...ejie.", "..........l...eeehhhhfffffffge..............e...ejjie..ejjie.", "...kk.....l......ehhgfffffffge.................ejjie...ejie..", "...kk.k....l.....egggfffffffge................ejjie...ejjie..", ".....kkk....l....effffffffffge................ejie...ejjie...", "......k..k...l...effffffffffge.................ee....ejje....", "........kkk......efffffffffffge.....................ejje.....", ".........k..kk...effffffffffffge...................ejjie.....", "............kk...effffffffffffffe...................eie......", "..................eeeeeeeeeeeeee.....................e......."] };

/**
 * The footswitch of v0.7.0, 36 px a side in the grid of 1 px, released and pressed: the hex nut, the ring of its hole,
 * the cap and the skirt, lit from the top left, with the shadow under it.
 */
const NICKEL = ["#1C0900", "#FAFAFB", "#D4D9DF", "#C0C5CA", "#929599", "#76797D", "#565658", "#14080052"];
/** @type {Drawing} */
const RELEASED = {
  palette: NICKEL,
  rows: [
    "....................................",
    "....................................",
    "...........aaaaaaaaaaaaaa...........",
    "..........aabbbbbbbbbbbbaa..........",
    ".........aabcccaaaaaaacddaa.........",
    "........aabccaabbbbbbaadddaa........",
    ".......aabccabbbccccbbaadddaa.......",
    "......aabccabbccccccccceadddaa......",
    ".....aabccabbcccccccccceeadddaa.....",
    "....aabccaabcccccccccccceacdddaa....",
    "...aabcccabbcccccccccccceaaddddaa...",
    "..aabccccabbcccccccccccceaadddddaa..",
    ".aabccccaabbcccccccccccceaaadddddaa.",
    ".abccccdaaabcccccccccccceaaabddddda.",
    ".abcccddaaabbcccccccccceeaaabcddeea.",
    ".abcddddaaabbbccccccccceaaaabceeeea.",
    ".abcddddaafabbbcccccccggagaabceeeea.",
    ".abcddddaafaaeecccceeegaagaabeeeeea.",
    ".aabddddaafbaaaeeeeeggaaggaaeeeeeaa.",
    ".haacdddaaafbbaaaaaaaagggaaaeeeeaah.",
    "..hacddddaafbbceeeeeefgggaaeeeeeah..",
    "...aacdddaaabbceeeeeefggaaaeeeeaa...",
    "...haacdddaaaaceeeeeefaaaaeeeeaah...",
    "....hacddddaaaaeeeeeeaaaaeeeeeah....",
    ".....aacddddaaaaaaaaaaaaeeeeeaa.....",
    ".....haacddddaaaaaaaaacceeeeaah.....",
    "......hacddeeeeeeeeeeeeeeeeeah......",
    ".......aacdeeeeeeeeeeeeeeeeaa.......",
    ".......haadddddddddddddddeaah.......",
    "........hafffffffffffffffgah........",
    ".........aaffffffffffffffaa.........",
    ".........haaaaaaaaaaaaaaaah.........",
    "..........haaaaaaaaaaaaaah..........",
    "...........hhhhhhhhhhhhhh...........",
    "....................................",
    "....................................",
  ],
};
/** @type {Drawing} */
const PRESSED = {
  palette: NICKEL,
  rows: [
    "....................................",
    "....................................",
    "...........aaaaaaaaaaaaaa...........",
    "..........aabbbbbbbbbbbbaa..........",
    ".........aabcccccccccccddaa.........",
    "........aabccccaaaaaaacdddaa........",
    ".......aabcccaabbbbbbaacdddaa.......",
    "......aabcccabbbccccbbaacdddaa......",
    ".....aabcccabbccccccccceacdddaa.....",
    "....aabcccabbcccccccccceeacdddaa....",
    "...aabcccaabcccccccccccceacddddaa...",
    "..aabccccabbcccccccccccceaadddddaa..",
    ".aabccccaabbcccccccccccceaaadddddaa.",
    ".abccccdaabbcccccccccccceaaabddddda.",
    ".abcccddaaabcccccccccccceaaabcddeea.",
    ".abcddddaaabbcccccccccceeaaabceeeea.",
    ".abcddddaaabbbccccccccceaaaabceeeea.",
    ".abcddddaafabbbcccccccggagaabeeeeea.",
    ".aabddddaafaaeecccceeegaagaaeeeeeaa.",
    ".haacdddaaabaaaeeeeeggaagaaaeeeeaah.",
    "..hacddddaafbbaaaaaaaagggaaeeeeeah..",
    "...aacdddaaabbceeeeeefggaaaeeeeaa...",
    "...haacdddaaaaceeeeeefaaaaeeeeaah...",
    "....hacddddaaaaeeeeeeaaaaeeeeeah....",
    ".....aacddddaaaaaaaaaaaaeeeeeaa.....",
    ".....haacddddaaaaaaaaacceeeeaah.....",
    "......hacddeeeeeeeeeeeeeeeeeah......",
    ".......aacdeeeeeeeeeeeeeeeeaa.......",
    ".......haadddddddddddddddeaah.......",
    "........hafffffffffffffffgah........",
    ".........aaffffffffffffffaa.........",
    ".........haaaaaaaaaaaaaaaah.........",
    "..........haaaaaaaaaaaaaah..........",
    "...........hhhhhhhhhhhhhh...........",
    "....................................",
    "....................................",
  ],
};
/**
 * The footswitch drawn by hand in v0.7.0 for the screens of SMALL_FACES, 27 px a side, released and pressed.
 * @type {Drawing}
 */
const SMALL_RELEASED = {
  palette: NICKEL,
  rows: [
    "...........................",
    "........aaaaaaaaaaa........",
    ".......abbbbbbbbbbba.......",
    "......abcccaaaaacddda......",
    ".....abcccabbbbbadddda.....",
    "....abcccabbcccbbadddda....",
    "...abcccabbcccccceadddda...",
    "..abcccabccccccccceadddda..",
    ".abccccabccccccccceaadddda.",
    ".abcccaabccccccccceaadddda.",
    ".abccdaabbccccccceeaabddda.",
    ".abcddaabbcccccceggaabceea.",
    ".abcddaafbcccceeggaaabceea.",
    ".aabddaafaeeeeeggaaaaeeeaa.",
    ".hacddaafbaaaaaaagaaaeeeah.",
    ".hacddaafbceeeeeggaaeeeeah.",
    "..hacddaabceeeefggaeeeeah..",
    "...hacdaaaaaaaaaaaaeeeah...",
    "...hacddaaaaaaaaaaaeeeah...",
    "....hacdddaaaaaacceeeah....",
    ".....hacdeeeeeeeeeeeah.....",
    "......haddddddddddeah......",
    ".......haffffffffgah.......",
    ".......haaaaaaaaaaah.......",
    "........haaaaaaaaah........",
    ".........hhhhhhhhh.........",
    "...........................",
  ],
};
/** @type {Drawing} */
const SMALL_PRESSED = {
  palette: NICKEL,
  rows: [
    "...........................",
    "........aaaaaaaaaaa........",
    ".......abbbbbbbbbbba.......",
    "......abcccccccccddda......",
    ".....abccccaaaaacdddda.....",
    "....abccccabbbbbacdddda....",
    "...abccccabbcccbbacdddda...",
    "..abccccabbcccccceacdddda..",
    ".abccccabccccccccceacdddda.",
    ".abccccabccccccccceaadddda.",
    ".abccdaabccccccccceaabddda.",
    ".abcddaabbccccccceeaabceea.",
    ".abcddaabbcccccceggaabceea.",
    ".aabddaafbcccceeggaaaeeeaa.",
    ".hacddaafaeeeeeggaaaaeeeah.",
    ".hacddaafbaaaaaaagaaaeeeah.",
    "..hacddaabceeeefggaeeeeah..",
    "...hacdaaaaaaaaaaaaeeeah...",
    "...hacddaaaaaaaaaaaeeeah...",
    "....hacdddaaaaaacceeeah....",
    ".....hacdeeeeeeeeeeeah.....",
    "......haddddddddddeah......",
    ".......haffffffffgah.......",
    ".......haaaaaaaaaaah.......",
    "........haaaaaaaaah........",
    ".........hhhhhhhhh.........",
    "...........................",
  ],
};

/**
 * The letters of the names: 3 cells wide, 7 high, M and W 5, N and Q 4, I 1. An accented capital has its accent in 3
 * rows over the capital, and Ç its cedilla in 2 rows under the line.
 * @type {Readonly<Record<string, readonly string[]>>}
 */
const LETTERS = {
  A: [".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  B: ["##.", "#.#", "#.#", "##.", "#.#", "#.#", "##."],
  C: [".##", "#..", "#..", "#..", "#..", "#..", ".##"],
  D: ["##.", "#.#", "#.#", "#.#", "#.#", "#.#", "##."],
  E: ["###", "#..", "#..", "##.", "#..", "#..", "###"],
  F: ["###", "#..", "#..", "##.", "#..", "#..", "#.."],
  G: [".##", "#..", "#..", "#.#", "#.#", "#.#", ".##"],
  H: ["#.#", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  I: ["#", "#", "#", "#", "#", "#", "#"],
  J: ["..#", "..#", "..#", "..#", "..#", "#.#", ".#."],
  K: ["#.#", "#.#", "##.", "#..", "##.", "#.#", "#.#"],
  L: ["#..", "#..", "#..", "#..", "#..", "#..", "###"],
  M: ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
  N: ["#..#", "##.#", "##.#", "#.##", "#.##", "#..#", "#..#"],
  O: [".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  P: ["##.", "#.#", "#.#", "##.", "#..", "#..", "#.."],
  Q: [".##.", "#..#", "#..#", "#..#", "#..#", "#.#.", ".#.#"],
  R: ["##.", "#.#", "#.#", "##.", "#.#", "#.#", "#.#"],
  S: [".##", "#..", "#..", ".#.", "..#", "..#", "##."],
  T: ["###", ".#.", ".#.", ".#.", ".#.", ".#.", ".#."],
  U: ["#.#", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
  V: ["#.#", "#.#", "#.#", "#.#", "#.#", ".#.", ".#."],
  W: ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
  X: ["#.#", "#.#", ".#.", ".#.", ".#.", "#.#", "#.#"],
  Y: ["#.#", "#.#", "#.#", ".#.", ".#.", ".#.", ".#."],
  Z: ["###", "..#", "..#", ".#.", "#..", "#..", "###"],
  "0": [".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "1": [".#", "##", ".#", ".#", ".#", ".#", ".#"],
  "2": ["##.", "..#", "..#", ".#.", "#..", "#..", "###"],
  "3": ["##.", "..#", "..#", ".#.", "..#", "..#", "##."],
  "4": ["#.#", "#.#", "#.#", "###", "..#", "..#", "..#"],
  "5": ["###", "#..", "#..", "##.", "..#", "..#", "##."],
  "6": [".##", "#..", "#..", "##.", "#.#", "#.#", ".#."],
  "7": ["###", "..#", "..#", ".#.", ".#.", ".#.", ".#."],
  "8": [".#.", "#.#", "#.#", ".#.", "#.#", "#.#", ".#."],
  "9": [".#.", "#.#", "#.#", ".##", "..#", "..#", "##."],
  "-": ["..", "..", "..", "##", "..", "..", ".."],
  " ": [".", ".", ".", ".", ".", ".", "."],
  "'": ["#", "#", ".", ".", ".", ".", "."],
  ".": [".", ".", ".", ".", ".", ".", "#"],
  "Á": ["..#", ".#.", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "À": ["#..", ".#.", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "Â": [".#.", "#.#", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "Ã": [".##", "##.", "...", ".#.", "#.#", "#.#", "###", "#.#", "#.#", "#.#"],
  "É": ["..#", ".#.", "...", "###", "#..", "#..", "##.", "#..", "#..", "###"],
  "Ê": [".#.", "#.#", "...", "###", "#..", "#..", "##.", "#..", "#..", "###"],
  "Ó": ["..#", ".#.", "...", ".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "Ô": [".#.", "#.#", "...", ".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "Õ": [".##", "##.", "...", ".#.", "#.#", "#.#", "#.#", "#.#", "#.#", ".#."],
  "Ú": ["..#", ".#.", "...", "#.#", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
  "Ü": ["#.#", "...", "...", "#.#", "#.#", "#.#", "#.#", "#.#", "#.#", "###"],
  "Í": [".#", "#.", "..", "#.", "#.", "#.", "#.", "#.", "#.", "#."],
  "Ç": [".##", "#..", "#..", "#..", "#..", "#..", ".##", ".#.", "#.."],
};

/**
 * The LCD letters of the display, 9 cells high, capitals with no accent: 4 cells wide, M, W, T, V, X and Y 5, I 1; a
 * space 2.
 * @type {Readonly<Record<string, readonly string[]>>}
 */
const LCD_GLYPHS = {
  A: [".##.", "#..#", "#..#", "#..#", "####", "#..#", "#..#", "#..#", "#..#"],
  B: ["###.", "#..#", "#..#", "#..#", "###.", "#..#", "#..#", "#..#", "###."],
  C: [".###", "#...", "#...", "#...", "#...", "#...", "#...", "#...", ".###"],
  D: ["###.", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", "###."],
  E: ["####", "#...", "#...", "#...", "###.", "#...", "#...", "#...", "####"],
  F: ["####", "#...", "#...", "#...", "###.", "#...", "#...", "#...", "#..."],
  G: [".###", "#...", "#...", "#...", "#.##", "#..#", "#..#", "#..#", ".###"],
  H: ["#..#", "#..#", "#..#", "#..#", "####", "#..#", "#..#", "#..#", "#..#"],
  I: ["#", "#", "#", "#", "#", "#", "#", "#", "#"],
  J: ["...#", "...#", "...#", "...#", "...#", "...#", "#..#", "#..#", ".##."],
  K: ["#..#", "#..#", "#.#.", "#.#.", "##..", "#.#.", "#.#.", "#..#", "#..#"],
  L: ["#...", "#...", "#...", "#...", "#...", "#...", "#...", "#...", "####"],
  M: ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#", "#...#", "#...#"],
  N: ["#..#", "#..#", "##.#", "##.#", "#.##", "#.##", "#..#", "#..#", "#..#"],
  O: [".##.", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."],
  P: ["###.", "#..#", "#..#", "#..#", "###.", "#...", "#...", "#...", "#..."],
  Q: [".##.", "#..#", "#..#", "#..#", "#..#", "#..#", "#.##", "#..#", ".###"],
  R: ["###.", "#..#", "#..#", "#..#", "###.", "#.#.", "#..#", "#..#", "#..#"],
  S: [".###", "#...", "#...", "#...", ".##.", "...#", "...#", "...#", "###."],
  T: ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
  U: ["#..#", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."],
  V: ["#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", ".#.#.", "..#..", "..#.."],
  W: ["#...#", "#...#", "#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
  X: ["#...#", "#...#", ".#.#.", ".#.#.", "..#..", ".#.#.", ".#.#.", "#...#", "#...#"],
  Y: ["#...#", "#...#", ".#.#.", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."],
  Z: ["####", "...#", "...#", "..#.", ".##.", ".#..", "#...", "#...", "####"],
  " ": ["..", "..", "..", "..", "..", "..", "..", "..", ".."],
};

/**
 * The LCD letters of a voice on the display: 6 cells wide, M, W, T, V, X and Y 7, I 1; a space 2.
 * @type {Readonly<Record<string, readonly string[]>>}
 */
const VOICE_GLYPHS = {
  A: [".####.", "#....#", "#....#", "#....#", "######", "#....#", "#....#", "#....#", "#....#"],
  B: ["#####.", "#....#", "#....#", "#....#", "#####.", "#....#", "#....#", "#....#", "#####."],
  C: [".#####", "#.....", "#.....", "#.....", "#.....", "#.....", "#.....", "#.....", ".#####"],
  D: ["#####.", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#####."],
  E: ["######", "#.....", "#.....", "#.....", "#####.", "#.....", "#.....", "#.....", "######"],
  F: ["######", "#.....", "#.....", "#.....", "#####.", "#.....", "#.....", "#.....", "#....."],
  G: [".#####", "#.....", "#.....", "#.....", "#..###", "#....#", "#....#", "#....#", ".#####"],
  H: ["#....#", "#....#", "#....#", "#....#", "######", "#....#", "#....#", "#....#", "#....#"],
  I: ["#", "#", "#", "#", "#", "#", "#", "#", "#"],
  J: [".....#", ".....#", ".....#", ".....#", ".....#", ".....#", "#....#", "#....#", ".####."],
  K: ["#....#", "#...#.", "#..#..", "#.#...", "##....", "#.#...", "#..#..", "#...#.", "#....#"],
  L: ["#.....", "#.....", "#.....", "#.....", "#.....", "#.....", "#.....", "#.....", "######"],
  M: ["#.....#", "##...##", "#.#.#.#", "#..#..#", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#"],
  N: ["#....#", "##...#", "#.#..#", "#.#..#", "#..#.#", "#..#.#", "#...##", "#....#", "#....#"],
  O: [".####.", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", ".####."],
  P: ["#####.", "#....#", "#....#", "#....#", "#####.", "#.....", "#.....", "#.....", "#....."],
  Q: [".####.", "#....#", "#....#", "#....#", "#....#", "#....#", "#..#.#", "#...#.", ".###.#"],
  R: ["#####.", "#....#", "#....#", "#....#", "#####.", "#..#..", "#...#.", "#....#", "#....#"],
  S: [".#####", "#.....", "#.....", "#.....", ".####.", ".....#", ".....#", ".....#", "#####."],
  T: ["#######", "...#...", "...#...", "...#...", "...#...", "...#...", "...#...", "...#...", "...#..."],
  U: ["#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", "#....#", ".####."],
  V: ["#.....#", "#.....#", "#.....#", ".#...#.", ".#...#.", "..#.#..", "..#.#..", "...#...", "...#..."],
  W: ["#.....#", "#.....#", "#.....#", "#.....#", "#..#..#", "#..#..#", "#.#.#.#", "##...##", "#.....#"],
  X: ["#.....#", ".#...#.", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", ".#...#.", "#.....#"],
  Y: ["#.....#", ".#...#.", ".#...#.", "..#.#..", "...#...", "...#...", "...#...", "...#...", "...#..."],
  Z: ["######", ".....#", "....#.", "....#.", "...#..", "..#...", ".#....", "#.....", "######"],
  " ": ["..", "..", "..", "..", "..", "..", "..", "..", ".."],
};

/**
 * The LCD letters of SAY SOMETHING and READY on the display: 5 cells wide, I 1; a space 2.
 * @type {Readonly<Record<string, readonly string[]>>}
 */
const STEP_GLYPHS = {
  A: [".###.", "#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "#...#"],
  B: ["####.", "#...#", "#...#", "#...#", "####.", "#...#", "#...#", "#...#", "####."],
  C: [".####", "#....", "#....", "#....", "#....", "#....", "#....", "#....", ".####"],
  D: ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
  E: ["#####", "#....", "#....", "#....", "####.", "#....", "#....", "#....", "#####"],
  F: ["#####", "#....", "#....", "#....", "####.", "#....", "#....", "#....", "#...."],
  G: [".####", "#....", "#....", "#....", "#..##", "#...#", "#...#", "#...#", ".####"],
  H: ["#...#", "#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "#...#"],
  I: ["#", "#", "#", "#", "#", "#", "#", "#", "#"],
  J: ["....#", "....#", "....#", "....#", "....#", "....#", "#...#", "#...#", ".###."],
  K: ["#...#", "#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#", "#...#"],
  L: ["#....", "#....", "#....", "#....", "#....", "#....", "#....", "#....", "#####"],
  M: ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#", "#...#", "#...#"],
  N: ["#...#", "##..#", "##..#", "#.#.#", "#.#.#", "#..##", "#..##", "#...#", "#...#"],
  O: [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
  P: ["####.", "#...#", "#...#", "#...#", "####.", "#....", "#....", "#....", "#...."],
  Q: [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", "#..##", "#...#", ".####"],
  R: ["####.", "#...#", "#...#", "#...#", "####.", "#..#.", "#...#", "#...#", "#...#"],
  S: [".####", "#....", "#....", "#....", ".###.", "....#", "....#", "....#", "####."],
  T: ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
  U: ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
  V: ["#...#", "#...#", "#...#", "#...#", ".#.#.", ".#.#.", ".#.#.", "..#..", "..#.."],
  W: ["#...#", "#...#", "#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
  X: ["#...#", "#...#", ".#.#.", ".#.#.", "..#..", ".#.#.", ".#.#.", "#...#", "#...#"],
  Y: ["#...#", "#...#", ".#.#.", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."],
  Z: ["#####", "....#", "....#", "...#.", "..#..", ".#...", "#....", "#....", "#####"],
  " ": ["..", "..", "..", "..", "..", "..", "..", "..", ".."],
};

/** @type {Face} */
const NAMES = { glyphs: LETTERS, cap: CAP };
/** @type {Face} */
const LCD = { glyphs: LCD_GLYPHS, cap: 9 };
/** @type {Face} */
const LCD_VOICE = { glyphs: VOICE_GLYPHS, cap: 9 };
/** @type {Face} */
const LCD_STEP = { glyphs: STEP_GLYPHS, cap: 9 };
/**
 * The check after READY, by the height of the letters it follows.
 * @type {Readonly<Record<number, readonly string[]>>}
 */
const CHECK = {
  7: [".....##", "....##.", "##.##..", ".###...", "..#...."],
  9: [".......##", "......##.", ".....##..", "##..##...", ".####....", "..##....."],
};

/** @param {Tone} tone */
function rgbOf(tone) {
  return rgb(tone[0], tone[1], tone[2]);
}

/**
 * The color of #RRGGBB, or of #RRGGBBAA with its alpha.
 * @param {string} hex
 */
function colorOf(hex) {
  const [r, g, b, a = 255] = [1, 3, 5, 7].filter((at) => at < hex.length).map((at) => parseInt(hex.slice(at, at + 2), 16));
  return rgb(r, g, b, a);
}

/**
 * @param {Brush} brush
 * @param {Drawing} drawing
 * @param {number} x0
 * @param {number} y0
 */
function drawAt(brush, { palette, rows }, x0, y0) {
  const colors = palette.map(colorOf);
  rows.forEach((row, j) => {
    for (let i = 0; i < row.length; i++) {
      const k = row.charCodeAt(i) - 97;
      if (k >= 0) dot(brush, x0 + i, y0 + j, colors[k]);
    }
  });
}

/**
 * The pixels of a drawing, one to a cell, for a canvas in the grid of 1 px.
 * @param {Drawing} drawing
 */
function pixels(drawing) {
  const width = drawing.rows[0].length, height = drawing.rows.length;
  const brush = { cells: new Uint32Array(width * height), width, height };
  drawAt(brush, drawing, 0, 0);
  return new ImageData(new Uint8ClampedArray(brush.cells.buffer), width, height);
}

/**
 * @param {Tone} a
 * @param {Tone} b
 * @param {number} t
 */
const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));

/**
 * @param {Tone} tone
 * @param {number} k
 */
const times = (tone, k) => tone.map((v) => Math.max(0, Math.min(255, Math.round(v * k))));

/**
 * @param {number} x
 * @param {number} y
 * @param {number} seed
 */
function speckle(x, y, seed) {
  const v = Math.sin(x * 127.1 + y * 311.7 + seed * 74.7) * 43758.5453;
  return v - Math.floor(v);
}

/** @param {string} id */
function seedOf(id) {
  let h = 7;
  for (const letter of id) h = (h * 31 + letter.charCodeAt(0)) | 0;
  return Math.abs(h) % 97;
}

/**
 * @param {string} letter
 * @param {Face} face
 */
const glyph = (letter, face) => (Object.hasOwn(face.glyphs, letter) ? face.glyphs[letter] : face.glyphs[" "]);

/**
 * @param {readonly string[]} rows
 * @param {Face} face
 */
const accented = (rows, face) => rows.length - face.cap === ACCENT;

/**
 * @param {string} letter
 * @param {Face} face
 */
function advance(letter, face) {
  const rows = glyph(letter, face), from = accented(rows, face) ? ACCENT : 0;
  return Math.max(0, ...rows.slice(from, from + face.cap).map((row) => row.lastIndexOf("#") + 1)) || rows[0].length;
}

/**
 * @param {string} text
 * @param {Face} face
 */
const widthOf = (text, face) => Math.max(0, [...text].reduce((cells, letter) => cells + advance(letter, face) + 1, -1));

/**
 * The glyphs of a text whose capitals start at the row top, each at its cell.
 * @param {string} text
 * @param {number} x0
 * @param {number} top
 * @param {Face} face
 */
function glyphsOf(text, x0, top, face) {
  /** @type {Glyph[]} */
  const glyphs = [];
  let x = x0;
  for (const letter of text) {
    const rows = glyph(letter, face);
    glyphs.push({ x, top, rows, accent: accented(rows, face) });
    x += advance(letter, face) + 1;
  }
  return glyphs;
}

/**
 * The cells of a text whose capitals start at the row top.
 * @param {string} text
 * @param {number} x0
 * @param {number} top
 * @param {Face} face
 */
function cellsOf(text, x0, top, face) {
  /** @type {[number, number][]} */
  const cells = [];
  for (const { x, rows, accent } of glyphsOf(text, x0, top, face)) {
    rows.forEach((row, j) => {
      for (let i = 0; i < row.length; i++) if (row[i] === "#") cells.push([x + i, top - (accent ? ACCENT : 0) + j]);
    });
  }
  return cells;
}

/**
 * The name in capitals on the fewest lines, up to three, that fit in room cells, broken at a space, a hyphen or a soft
 * hyphen, with the lines as even as they can be; on one line when none fits.
 * @param {string} name
 * @param {number} room
 */
function lines(name, room) {
  const upper = name.toUpperCase();
  /** @param {string} text */
  const bare = (text) => text.replaceAll("\u00AD", "").trim();
  /** @type {number[]} */
  const cuts = [];
  for (let i = 0; i < upper.length; i++) if (" -\u00AD".includes(upper[i])) cuts.push(i);
  /** @param {number[]} at */
  const split = (at) => {
    const parts = [];
    let from = 0;
    for (const c of at) {
      parts.push(bare(upper.slice(from, c) + (upper[c] === " " ? "" : "-")));
      from = c + 1;
    }
    return [...parts, bare(upper.slice(from))];
  };
  const ways = [[[]], cuts.map((c) => [c]), cuts.flatMap((a, i) => cuts.slice(i + 1).map((b) => [a, b]))];
  for (const each of ways) {
    /** @type {string[] | null} */
    let best = null;
    let widest = Infinity;
    for (const at of each) {
      const parts = split(at), wide = Math.max(...parts.map((part) => widthOf(part, NAMES)));
      if (parts.every(Boolean) && wide <= room && wide < widest) [best, widest] = [parts, wide];
    }
    if (best) return best;
  }
  return [bare(upper)];
}

/**
 * The box of an icon of w x h cells: in the middle of the stompbox, centered on the rows from top to bottom, or from top
 * down when it is taller.
 * @param {number} w
 * @param {number} h
 * @param {number} width
 * @param {number} top
 * @param {number} bottom
 * @returns {Box}
 */
function iconBox(w, h, width, top, bottom) {
  return [Math.round(width / 2 - w / 2), top + Math.max(0, Math.floor((bottom - top - h) / 2)), w, h];
}

/**
 * The enamel with its corners cut in a stair of three cells, the outline, the light on the top and the left edges and
 * the dark on the others, the wall at the foot, and the shadow on the felt, one cell to the right and two below. The
 * enamel has no speckle in the box `smooth` and the cell around it, so the fine lines of the icon read on it.
 * A framed body has the gold frame of FRAME cells inside its outline, down to its wall, in place of the light and the
 * dark edges: each cell takes the tone of its distance to the outline, or to the cut corner.
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 * @param {Tone} enamel
 * @param {number} seed
 * @param {Box} smooth
 * @param {boolean} framed
 */
function body(brush, width, height, enamel, seed, [sx, sy, sw, sh], framed) {
  const light = rgbOf(mix(enamel, [255, 250, 236], 0.24)), dim = rgbOf(times(enamel, 0.56));
  const wall = rgbOf(times(enamel, 0.64)), seam = rgbOf(mix(enamel, OUTLINE_TONE, 0.5));
  /**
   * @param {number} x
   * @param {number} y
   */
  const inside = (x, y) =>
    x >= 0 && y >= 0 && x < width && y < height && Math.min(x, width - 1 - x) + Math.min(y, height - 1 - y) >= 4;
  /**
   * @param {number} x
   * @param {number} y
   */
  const plain = (x, y) => x >= sx - 1 && x <= sx + sw && y >= sy - 1 && y <= sy + sh;
  for (let y = 0; y < height + 2; y++) {
    for (let x = 0; x < width + 1; x++) if (!inside(x, y) && inside(x - 1, y - 2)) dot(brush, x, y, FELT_SHADOW);
  }
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const ex = Math.min(x, width - 1 - x), ey = Math.min(y, height - 1 - y), edge = Math.min(ex, ey);
      if (ex + ey < 4) continue;
      const topLeft = ey <= ex ? y < height / 2 : x < width / 2;
      const depth = Math.min(ex, y, height - WALL_ROWS - y, ex + ey - 4);
      let color;
      if (edge === 0 || ex + ey === 4) color = OUTLINE;
      else if (framed && y < height - WALL_ROWS && depth <= FRAME) {
        const lit = (x < width / 2 && ex <= FRAME) || (y < height / 2 && y <= FRAME);
        color = (lit ? GOLD_LIGHT : GOLD_SHADOW)[depth - 1];
      } else if (edge === 1 || ex + ey === 5) color = topLeft ? light : dim;
      else if (y >= height - WALL_ROWS) color = y === height - WALL_ROWS ? seam : wall;
      else {
        const h = plain(x, y) ? 0.5 : speckle(x, y, seed);
        color = rgbOf(times(enamel, (1.05 - (0.1 * y) / height) * (h < 0.07 ? 0.9 : h > 0.95 ? 1.08 : 1)));
      }
      dot(brush, x, y, color);
    }
  }
}

/**
 * @param {Brush} brush
 * @param {number} x0
 * @param {number} y0
 */
function screw(brush, x0, y0) {
  SCREW.forEach((row, j) => {
    [...row].forEach((code, i) => dot(brush, x0 + i, y0 + j, BRASS[code]));
  });
  dot(brush, x0 + 1, y0 + 3, SCREW_SHADOW);
  dot(brush, x0 + 2, y0 + 3, SCREW_SHADOW);
}

/**
 * @param {number} i
 * @param {number} j
 */
const bulb = (i, j) => i >= 0 && j >= 0 && i < 8 && j < 8 && Math.hypot(i - 3.5, j - 3.5) <= 4.1;

/**
 * The LED, 8 cells across. Out: the dark dome in its rim, with a gleam. Lit: the red bulb with its light, and the glow
 * around it in a checkerboard, kept off the letters of the name.
 * @param {Brush} brush
 * @param {number} x0
 * @param {number} y0
 * @param {boolean} on
 * @param {(x: number, y: number) => boolean} near
 */
function led(brush, x0, y0, on, near) {
  if (!on) {
    for (let j = 0; j < 8; j++) {
      for (let i = 0; i < 8; i++) {
        const dx = i - 3.5, dy = j - 3.5, r = Math.hypot(dx, dy);
        if (r > 4.1) continue;
        const gleam = (i === 2 && j === 2) || (i === 3 && j === 2) || (i === 2 && j === 3);
        const index = dx + dy > 2.6 ? 3 : dx + dy > 0.6 ? 2 : Math.hypot(dx + 0.5, dy + 0.5) < 1.2 ? 4 : 1;
        dot(brush, x0 + i, y0 + j, r > 3.2 ? OUTLINE : gleam ? LED_OFF[0] : LED_OFF[index]);
      }
    }
    return;
  }
  for (let j = -4; j < 12; j++) {
    for (let i = -4; i < 12; i++) {
      const r = Math.hypot(i - 3.5, j - 3.5);
      if (r > 4.1 && r <= 7.1 && (i + j) % 2 === 0 && !near(x0 + i, y0 + j)) dot(brush, x0 + i, y0 + j, LED_ON.glow);
    }
  }
  /**
   * @param {number} i
   * @param {number} j
   */
  const shine = (i, j) => (i === 2 || i === 3) && (j === 2 || j === 3);
  for (let j = 0; j < 8; j++) {
    for (let i = 0; i < 8; i++) {
      if (!bulb(i, j)) continue;
      const around = shine(i + 1, j) || shine(i - 1, j) || shine(i, j + 1) || shine(i, j - 1);
      const inner = shine(i, j) ? LED_ON.shine : around ? LED_ON.halo : i === 6 || j === 6 ? LED_ON.shade : LED_ON.body;
      dot(brush, x0 + i, y0 + j, Math.hypot(i - 3.5, j - 3.5) > 3.2 ? LED_ON.rim : inner);
    }
  }
}

/**
 * The lines of the name in cream on one plate: the letters, every cell around them, and the holes and the bays that
 * the plate closes around, so no cell of enamel is left inside it.
 * @param {Board} brush
 * @param {Line[]} placed
 * @param {number} plate
 */
function nameplate(brush, placed, plate) {
  const W = brush.width;
  /**
   * @param {number} x
   * @param {number} y
   */
  const key = (x, y) => y * W + x;
  /** @type {Set<number>} */
  const letters = new Set();
  /** @type {Set<number>} */
  const block = new Set();
  for (const [text, x0, top] of placed) {
    for (const [x, y] of cellsOf(text, x0, top, NAMES)) if (x >= 0 && x < W) letters.add(key(x, y));
  }
  for (const k of letters) {
    const x = k % W, y = (k - x) / W;
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) if (x + dx >= 0 && x + dx < W) block.add(key(x + dx, y + dy));
    }
  }
  /**
   * @param {number} x
   * @param {number} y
   */
  const held = (x, y) => x >= 0 && x < W && block.has(key(x, y));
  /** @param {(x: number, y: number) => boolean} closes */
  const close = (closes) => {
    /** @type {number[]} */
    const found = [];
    for (const k of block) {
      const x = k % W, y = (k - x) / W;
      for (const [i, j] of SIDES) {
        const k = key(x + i, y + j);
        if (x + i >= 0 && x + i < W && !block.has(k) && closes(x + i, y + j)) found.push(k);
      }
    }
    for (const k of found) block.add(k);
  };
  close((x, y) => SIDES.filter(([i, j]) => held(x + i, y + j)).length >= 3);
  close((x, y) => SIDES.every(([i, j]) => held(x + i, y + j)));
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (const k of block) {
    const x = k % W, y = (k - x) / W;
    [x0, x1, y0, y1] = [Math.min(x0, x), Math.max(x1, x), Math.min(y0, y), Math.max(y1, y)];
  }
  /** @type {Set<number>} */
  const out = new Set();
  /** @type {[number, number][]} */
  const queue = [];
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) {
      if ((x === x0 || x === x1 || y === y0 || y === y1) && !block.has(key(x, y))) {
        out.add(key(x, y));
        queue.push([x, y]);
      }
    }
  }
  for (let next = queue.pop(); next; next = queue.pop()) {
    for (const [i, j] of SIDES) {
      const x = next[0] + i, y = next[1] + j;
      if (x >= x0 && x <= x1 && y >= y0 && y <= y1 && !block.has(key(x, y)) && !out.has(key(x, y))) {
        out.add(key(x, y));
        queue.push([x, y]);
      }
    }
  }
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (!out.has(key(x, y))) block.add(key(x, y));
  const { texts } = brush;
  for (const k of block) if (texts || !letters.has(k)) dot(brush, k % W, (k - (k % W)) / W, plate);
  if (!texts) {
    for (const k of letters) dot(brush, k % W, (k - (k % W)) / W, CREAM);
    return;
  }
  for (const [text, x, top] of placed) {
    texts.push({ glyphs: glyphsOf(text, x, top, NAMES), color: CREAM, second: 0, plate, from: 0, to: W, framed: false });
  }
}

/**
 * @param {HTMLButtonElement} button
 * @param {string} name
 * @param {Tone} enamel
 * @param {Drawing} icon
 * @param {boolean} on
 * @param {number} seed
 * @param {Footswitch} foot
 * @param {Screen} screen
 * @returns {Sheet}
 */
function stompbox(button, name, enamel, icon, on, seed, foot, screen) {
  return (brush) => {
    const board = boardOf(brush);
    const width = board.width - 1, height = board.height - 2, middle = Math.round(width / 2);
    const box = iconBox(icon.rows[0].length, icon.rows.length, width, ICON_TOP, ICON_BOTTOM);
    body(board, width, height, enamel, seed, box, false);
    for (const [x, y] of [[3, 3], [width - 6, 3], [3, height - 10], [width - 6, height - 10]]) screw(board, x, y);
    native(board, box, (own) => drawAt(own, icon, box[0], box[1]));
    const shown = lines(name, width - 7), written = covers(shown.join(" "), LETTERS);
    const placed = shown.map((text, k) => {
      /** @type {Line} */
      const line = [text, Math.round(width / 2 - widthOf(text, NAMES) / 2), NAME_TOP[shown.length] + k * PITCH[shown.length]];
      return line;
    });
    const near = around(placed);
    native(board, [middle - 4, LED_TOP, 8, 8], (own) => led(own, middle - 4, LED_TOP, on, (x, y) => near.has(`${x},${y}`)));
    button.toggleAttribute("data-drawn", written);
    if (written) native(board, null, (own) => nameplate(own, placed, rgbOf(mix(enamel, OUTLINE_TONE, 0.5))));
    foot.lay(button, CELL * middle, CELL * FOOT_TOP + FOOT / 2);
    screen.show(button, board);
  };
}

/**
 * The cells up to two cells from the letters of the lines, which the glow of a lit LED leaves alone.
 * @param {Line[]} placed
 */
function around(placed) {
  return new Set(placed.flatMap(([text, x, y]) => cellsOf(text, x, y, NAMES)).flatMap(([x, y]) =>
    [-2, -1, 0, 1, 2].flatMap((dy) => [-2, -1, 0, 1, 2].map((dx) => `${x + dx},${y + dy}`))));
}

/**
 * A line in the letters of the names, with one cell of the plate around each letter.
 * @param {Board} brush
 * @param {Line} line
 * @param {number} color
 * @param {number} plate
 */
function outlined(brush, [text, x0, top], color, plate) {
  const cells = cellsOf(text, x0, top, NAMES), letters = new Set(cells.map(([x, y]) => `${x},${y}`));
  for (const [x, y] of cells) {
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) if (!letters.has(`${x + dx},${y + dy}`)) dot(brush, x + dx, y + dy, plate);
    }
  }
  for (const [x, y] of cells) dot(brush, x, y, brush.texts ? plate : color);
  const glyphs = glyphsOf(text, x0, top, NAMES);
  brush.texts?.push({ glyphs, color, second: 0, plate, from: 0, to: brush.width, framed: false });
}

/**
 * The display of the pedal, DISPLAY_WIDTH x DISPLAY_HEIGHT cells from x0, y0: the outline, the dark inner edge, the
 * glass, lit amber in the middle while the pedal is on, and under it the light rim of its recess. The text has no
 * outline and sits in the middle: a voice in LCD_VOICE, SAY SOMETHING and READY in LCD_STEP, with 4 cells between the
 * words and 2 cells of margin on the glass; else in LCD, with no margin; else in the letters of the names, cut at the
 * glass. The check of READY comes 4 cells after the text. LISTENING is in the letters of the names, with the blocks of
 * its bar after it: 3 x 5 cells, 3 cells after the text and 1 apart, the lit ones amber and the others hollow; or, when
 * the word leaves no room for those, 2 x 5, 2 cells after it, the others filled in a darker amber.
 * A text with a letter the letters of the names lack gets only the glass: no text, no blocks and no check.
 * Gives back whether it wrote the text.
 * @param {Board} brush
 * @param {number} x0
 * @param {number} y0
 * @param {Shown} shown
 * @param {boolean} on
 * @param {Tone} enamel
 */
function display(brush, x0, y0, shown, on, enamel) {
  const w = DISPLAY_WIDTH, h = DISPLAY_HEIGHT;
  for (let j = 0; j < h; j++) {
    for (let i = 0; i < w; i++) {
      const edge = Math.min(i, j, w - 1 - i, h - 1 - j);
      dot(brush, x0 + i, y0 + j, edge === 0 ? OUTLINE : edge === 1 ? GLASS_EDGE : edge === 2 || !on ? GLASS : GLASS_LIT);
    }
  }
  const rim = rgbOf(mix(enamel, RECESS, 0.3));
  for (let i = 1; i < w - 1; i++) dot(brush, x0 + i, y0 + h, rim);
  const color = on && !shown.out ? AMBER : AMBER_OFF, room = w - 6, from = x0 + 2, to = x0 + w - 2;
  const bar = shown.step === "listening", check = shown.step === "ready";
  const text = shown.text;
  let face = NAMES, blockWidth = 0, extra;
  if (bar) {
    blockWidth = widthOf(text, NAMES) + 3 + shown.blocks * 4 - 1 <= room ? 3 : 2;
    extra = blockWidth + shown.blocks * (blockWidth + 1) - 1;
  } else {
    const wide = check || shown.step === "say" ? LCD_STEP : LCD_VOICE;
    /** @param {Face} f */
    const tail = (f) => (check ? 4 + CHECK[f.cap][0].length : 0);
    /**
     * @param {Face} f
     * @param {number} margin
     */
    const fits = (f, margin) => covers(text, f.glyphs) && widthOf(text, f) + tail(f) <= room - 2 * margin;
    if (fits(wide, 2)) face = wide;
    else if (fits(LCD, 0)) face = LCD;
    extra = tail(face);
  }
  if (!covers(text, face.glyphs)) return false;
  const width = widthOf(text, face), x = Math.max(from, Math.round(x0 + (w - width - extra) / 2));
  const top = y0 + 2 + Math.floor((h - 4 - face.cap) / 2);
  const tall = face.cap - 2, second = blockWidth === 2 ? AMBER_EMPTY : AMBER_OFF;
  /** @type {Glyph[]} */
  const marks = [];
  for (let k = 0; k < shown.blocks; k++) {
    const rows = Array.from({ length: tall }, (_, j) => Array.from({ length: blockWidth }, (_, i) => {
      const edge = blockWidth === 2 || i === 0 || j === 0 || i === blockWidth - 1 || j === tall - 1;
      return k < shown.lit ? "#" : edge ? "+" : ".";
    }).join(""));
    marks.push({ x: x + width + blockWidth + k * (blockWidth + 1), top: top + 1, rows, accent: false });
  }
  if (check) marks.push({ x: x + width + 4, top: top + 1, rows: CHECK[face.cap], accent: false });
  native(brush, null, (own) => {
    if (own.texts) {
      own.texts.push({ glyphs: glyphsOf(text, x, top, face), color, second, plate: 0, from, to, framed: false });
      own.texts.push({ glyphs: marks, color, second, plate: 0, from, to, framed: false });
      return;
    }
    for (const [cx, cy] of cellsOf(text, x, top, face)) if (cx >= from && cx < to) dot(own, cx, cy, color);
    for (const mark of marks) {
      mark.rows.forEach((row, j) => {
        for (let i = 0; i < row.length; i++) if (row[i] !== ".") dot(own, mark.x + i, mark.top + j, row[i] === "#" ? color : second);
      });
    }
  });
  return true;
}

/**
 * The voice changer pedal: the framed body, the screws, the LED, its name, the display and the voices, and the head
 * with the two faces and the footswitch put in place.
 * @param {HTMLButtonElement} button
 * @param {string} name
 * @param {Tone} enamel
 * @param {boolean} on
 * @param {number} seed
 * @param {Shown} shown
 * @param {Footswitch} foot
 * @param {Faces} faces
 * @param {Screen} screen
 * @returns {Sheet}
 */
function voiceChanger(button, name, enamel, on, seed, shown, foot, faces, screen) {
  return (brush) => {
    const board = boardOf(brush);
    const width = board.width - 1, height = board.height - 2, middle = Math.round(width / 2), left = middle - 4;
    const pedal = /** @type {HTMLElement} */ (button.parentElement), voices = pedal.querySelectorAll("[data-voice]");
    const rows = TWO_FACES.rows;
    const box = iconBox(Math.ceil(rows[0].length / CELL), Math.ceil(rows.length / CELL), width, FACES_TOP, FACES_BOTTOM);
    body(board, width, height, enamel, seed, box, true);
    for (const [x, y] of [[6, 6], [width - 9, 6], [6, height - 12], [width - 9, height - 12]]) screw(board, x, y);
    const voiceLines = shown.voices.map(([voice], k) => {
      const text = voice.toUpperCase();
      /** @type {Line} */
      const line = [text, k ? left + 16 : left - 8 - widthOf(text, NAMES), VOICE_TOP];
      return line;
    });
    const near = around(voiceLines);
    native(board, [left, PEDAL_LED_TOP, 8, 8], (own) => led(own, left, PEDAL_LED_TOP, on, (x, y) => near.has(`${x},${y}`)));
    const plate = rgbOf(mix(enamel, OUTLINE_TONE, 0.5)), title = name.toUpperCase(), titled = covers(title, LETTERS);
    button.toggleAttribute("data-drawn", titled);
    /** @type {Line} */
    const titleLine = [title, Math.round(width / 2 - widthOf(title, NAMES) / 2), TITLE_TOP];
    if (titled) native(board, null, (own) => nameplate(own, [titleLine], plate));
    const lit = display(board, Math.round((width - DISPLAY_WIDTH) / 2), DISPLAY_TOP, shown, on, enamel);
    /** @type {HTMLElement} */ (pedal.querySelector(".display")).toggleAttribute("data-drawn", lit);
    voiceLines.forEach((line, k) => {
      const [voice, chosen] = shown.voices[k], written = covers(line[0], LETTERS);
      voices[k].toggleAttribute("data-drawn", written);
      const x0 = line[1] - 3, y0 = VOICE_TOP - 3, x1 = line[1] + widthOf(line[0], NAMES) + 2, y1 = VOICE_TOP + CAP + 2;
      /** @type {Box} */
      const frame = [x0, y0, x1 - x0 + 1, y1 - y0 + 1];
      const color = chosen ? CREAM : rgbOf(mix(enamel, CREAM_TONE, MAUVE));
      if (written) native(board, frame, (own) => outlined(own, line, color, plate));
      if (voice !== shown.hovered) return;
      const label = written && board.texts?.at(-1);
      if (label) {
        label.framed = true;
        return;
      }
      native(board, frame, (own) => {
        for (let y = y0; y <= y1; y++) {
          for (let x = x0; x <= x1; x++) if (x === x0 || x === x1 || y === y0 || y === y1) dot(own, x, y, AMBER);
        }
      });
    });
    faces.lay(button, CELL * box[0] + rows[0].length / 2, CELL * box[1] + rows.length / 2);
    foot.lay(button, CELL * middle, CELL * PEDAL_FOOT_TOP + FOOT / 2);
    screen.show(button, board);
  };
}

/** @type {Map<Drawing, ImageData>} */
const images = new Map();

/** @param {Drawing} drawing */
function imageOf(drawing) {
  const image = images.get(drawing) ?? pixels(drawing);
  images.set(drawing, image);
  return image;
}

/** @param {number} value */
const whole = (value) => Math.abs(value - Math.round(value)) < ROUNDING;

/**
 * How the pieces of the grid of 1 px show, from the screen px to a px of the desk, as v0.7.0 chose it (regime): at a
 * whole number, and above 1 off the multiples of SMALL_STEP, in the px of the desk, as drawn, with times 0. Else from
 * a whole screen px, times x times screen px to a pixel: the small drawings at a whole multiple of SMALL_STEP, the
 * drawings of the desk from SMALL_UNDER to 1, and the small drawings under SMALL_UNDER, one screen px to a pixel. A
 * pixel on part of a screen px lost one row and one column in four at 0.75.
 */
function onScreen() {
  const ratio = scale.factor * devicePixelRatio, steps = ratio / SMALL_STEP;
  if (whole(ratio) || (ratio > 1 && !whole(steps))) return { ratio, small: false, times: 0 };
  if (whole(steps)) return { ratio, small: true, times: Math.round(steps) };
  return { ratio, small: ratio < SMALL_UNDER - ROUNDING, times: 1 };
}

/**
 * The transparent px to add after n px of a drawing shown times x times screen px to a pixel, so that its size in CSS
 * px is a whole number of 1 / LAYOUT_STEPS px, the step of the layout of the browser, which else cuts its last screen
 * px (folga of v0.7.0); 0 when no slack under SLACK_MOST does it.
 * @param {number} n
 * @param {number} times
 * @param {number} ratio
 */
function slack(n, times, ratio) {
  for (let more = 0; more < SLACK_MOST; more++) {
    const steps = ((times * (n + more)) / ratio) * LAYOUT_STEPS;
    if (Math.abs(steps - Math.round(steps)) < ROUNDING) return more;
  }
  return 0;
}

/**
 * Puts a canvas with the middle of its drawing, width x height screen px, at x, y px of the button, from a whole screen
 * px, times x times screen px to a px of the canvas (pecaNaTela of v0.7.0).
 * @param {HTMLCanvasElement} canvas
 * @param {HTMLElement} button
 * @param {number} x
 * @param {number} y
 * @param {number} width
 * @param {number} height
 * @param {number} times
 */
function layAt(canvas, button, x, y, width, height, times) {
  const box = button.getBoundingClientRect(), { factor } = scale, ratio = factor * devicePixelRatio;
  const left = box.left + button.clientLeft * factor, top = box.top + button.clientTop * factor;
  const X = Math.round((left + x * factor) * devicePixelRatio - width / 2);
  const Y = Math.round((top + y * factor) * devicePixelRatio - height / 2);
  Object.assign(canvas.style, {
    left: `${(X / devicePixelRatio - left) / factor}px`,
    top: `${(Y / devicePixelRatio - top) / factor}px`,
    width: `${(times * canvas.width) / ratio}px`,
    height: `${(times * canvas.height) / ratio}px`,
  });
}

/**
 * The board of a brush: the brush itself where a cell is a whole number of screen px; else with a list for its texts,
 * or, from NATIVE_FROM to NATIVE_UNDER screen px to a px of the desk, for its native pieces.
 * @param {Brush} brush
 * @returns {Board}
 */
function boardOf(brush) {
  const ratio = scale.factor * devicePixelRatio;
  if (whole(CELL * ratio)) return brush;
  const deskSize = ratio >= NATIVE_FROM - ROUNDING && ratio < NATIVE_UNDER - ROUNDING;
  return deskSize ? { ...brush, natives: [] } : { ...brush, texts: [] };
}

/**
 * Draws a piece on the board or, where the board keeps native pieces, on a brush of its own, kept with its box: the box
 * given, or that of the cells it drew (nativo of v0.7.0).
 * @param {Board} board
 * @param {Box | null} box
 * @param {(brush: Board) => void} draw
 */
function native(board, box, draw) {
  if (!board.natives) {
    draw(board);
    return;
  }
  const brush = { cells: new Uint32Array(board.cells.length), width: board.width, height: board.height };
  draw(brush);
  let x0 = Infinity, x1 = -1, y0 = Infinity, y1 = -1;
  if (!box) brush.cells.forEach((color, at) => {
    const x = at % brush.width, y = (at - x) / brush.width;
    if (color >>> 24) [x0, x1, y0, y1] = [Math.min(x0, x), Math.max(x1, x), Math.min(y0, y), Math.max(y1, y)];
  });
  board.natives.push({ brush, box: box ?? [x0, y0, x1 - x0 + 1, y1 - y0 + 1] });
}

/**
 * The width in screen px of each of n cells of a glyph at s screen px a cell, the same from both sides in, each from
 * the nearest whole px of its exact edges, a tie thin for thin bands and thick for thick ones; and the offset of each
 * edge (faixas of v0.7.0). At 1.5, a glyph 3 cells wide is 1 2 1 px, and one 7 cells high is 2 1 2 1 2 1 2.
 * @param {number} n
 * @param {number} s
 * @param {boolean} thick
 */
function bands(n, s, thick) {
  const edge = (/** @type {number} */ v) => Math.round(Math.round(v * 1e6) / 1e6 + (thick ? TIE : -TIE));
  const widths = Array.from({ length: n }, (_, j) => {
    const k = Math.min(j, n - 1 - j);
    return edge((k + 1) * s) - edge(k * s);
  });
  const offsets = [0];
  for (const width of widths) offsets.push(offsets[offsets.length - 1] + width);
  return { widths, offsets };
}

/**
 * The board at s screen px a cell, for a cell that is not a whole number of screen px (pintaTela of v0.7.0). Each cell
 * covers the screen px from round(i * s) to round((i + 1) * s). Over the cells go the native pieces, each cell at 2 x 2
 * screen px and each box centered where its cells put it; then the texts, glyph by glyph, each glyph from a whole
 * screen px with its columns and its rows from bands(), so a letter has the same px in every text, the gap of one cell
 * between glyphs the same along the line, and each line centered where its cells put it. A plate grows where a letter
 * reached its edge, so its outline stays a screen cell wide, and a framed text gets its amber frame two cells from its
 * letters as set.
 * @param {Board} board
 * @param {number} s
 */
function screenImage(board, s) {
  const width = Math.round(board.width * s), height = Math.round(board.height * s);
  const screen = { cells: new Uint32Array(width * height), width, height };
  /**
   * @param {number} n
   * @param {number} px
   */
  const cellsAt = (n, px) => {
    const at = new Int32Array(px);
    for (let i = 0; i < n; i++) for (let p = Math.round(i * s); p < Math.min(px, Math.round((i + 1) * s)); p++) at[p] = i;
    return at;
  };
  const cellX = cellsAt(board.width, width), cellY = cellsAt(board.height, height);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) screen.cells[y * width + x] = board.cells[cellY[y] * board.width + cellX[x]];
  }
  for (const { brush, box: [bx, by, bw, bh] } of board.natives ?? []) {
    const x0 = Math.round((bx + bw / 2) * s - (CELL * bw) / 2), y0 = Math.round((by + bh / 2) * s - (CELL * bh) / 2);
    brush.cells.forEach((color, at) => {
      if (!(color >>> 24)) return;
      const i = at % brush.width, j = (at - i) / brush.width;
      for (let dy = 0; dy < CELL; dy++) {
        for (let dx = 0; dx < CELL; dx++) dot(screen, x0 + CELL * (i - bx) + dx, y0 + CELL * (j - by) + dy, color);
      }
    });
  }
  const gap = bands(1, s, true).widths[0], reach = Math.max(1, Math.round(s - 0.25));
  for (const { glyphs, color, second, plate, from, to, framed } of board.texts ?? []) {
    const left = Math.round(from * s), right = Math.min(width, Math.round(to * s));
    /** @type {Set<number>} */
    const set = new Set();
    const at = [0];
    for (let g = 1; g < glyphs.length; g++) {
      const before = glyphs[g - 1], n = Math.max(...before.rows.map((row) => row.length));
      at.push(at[g - 1] + bands(n, s, false).offsets[Math.min(n, glyphs[g].x - before.x - 1)] + gap);
    }
    const first = glyphs[0], last = glyphs[glyphs.length - 1];
    const start = first ? Math.round(first.x * s + ((last.x - first.x) * s - at[at.length - 1]) / 2) : 0;
    glyphs.forEach(({ top, rows, accent }, g) => {
      const lift = accent ? ACCENT : 0, across = bands(Math.max(...rows.map((row) => row.length)), s, false).offsets;
      const down = bands(rows.length - lift, s, true).offsets, up = bands(ACCENT, s, false).offsets;
      const x0 = start + at[g], y0 = Math.round(top * s);
      rows.forEach((row, j) => {
        const [ya, yb] = j < lift ? [y0 - up[ACCENT] + up[j], y0 - up[ACCENT] + up[j + 1]]
          : [y0 + down[j - lift], y0 + down[j - lift + 1]];
        for (let i = 0; i < row.length; i++) {
          const tone = row[i] === "#" ? color : row[i] === "+" ? second : 0;
          if (!tone) continue;
          for (let y = Math.max(0, ya); y < Math.min(height, yb); y++) {
            for (let x = Math.max(left, x0 + across[i]); x < Math.min(right, x0 + across[i + 1]); x++) {
              screen.cells[y * width + x] = tone;
              set.add(y * width + x);
            }
          }
        }
      });
    });
    for (const k of plate ? set : []) {
      const x = k % width, y = (k - x) / width;
      for (let Y = Math.max(0, y - reach); Y <= Math.min(height - 1, y + reach); Y++) {
        for (let X = Math.max(0, x - reach); X <= Math.min(width - 1, x + reach); X++) {
          if (!set.has(Y * width + X)) screen.cells[Y * width + X] = plate;
        }
      }
    }
    if (!framed) continue;
    let x0 = width, x1 = -1, y0 = height, y1 = -1;
    for (const k of set) {
      const x = k % width, y = (k - x) / width;
      [x0, x1, y0, y1] = [Math.min(x0, x), Math.max(x1, x), Math.min(y0, y), Math.max(y1, y)];
    }
    const d = Math.round(2 * s) + reach;
    for (let y = Math.max(0, y0 - d); y <= Math.min(height - 1, y1 + d); y++) {
      for (let x = Math.max(0, x0 - d); x <= Math.min(width - 1, x1 + d); x++) {
        if (x < x0 - d + reach || x > x1 + d - reach || y < y0 - d + reach || y > y1 + d - reach) screen.cells[y * width + x] = AMBER;
      }
    }
  }
  return new ImageData(new Uint8ClampedArray(screen.cells.buffer), width, height);
}

/**
 * The canvas of a stompbox painted at screen px. show(button, board) paints the board there where a cell is not a whole
 * number of screen px, and shows it after the canvas of the engine, in place of it; elsewhere it takes the canvas out
 * and shows the canvas of the engine again. The canvas sits from the whole screen px nearest to the corner of the
 * button, with the slack of slack(), so each of its px shows on one screen px (pintaTela of v0.7.0, as it laid it off
 * the grid of a quarter screen px); again() lays it once more, after the scale of the desk changed.
 */
function screenCanvas() {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = FINE_CANVAS;
  const pen = /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d"));
  /** @type {[HTMLElement, ImageData] | null} */
  let painted = null;
  const again = () => {
    if (!painted) return;
    const [button, image] = painted, ratio = scale.factor * devicePixelRatio;
    canvas.width = image.width + slack(image.width, 1, ratio);
    canvas.height = image.height + slack(image.height, 1, ratio);
    pen.putImageData(image, 0, 0);
    layAt(canvas, button, image.width / ratio / 2, image.height / ratio / 2, image.width, image.height, 1);
  };
  canvas.addEventListener("contextrestored", () => painted && pen.putImageData(painted[1], 0, 0));
  return {
    again,
    /**
     * @param {HTMLElement} button
     * @param {Board} board
     */
    show(button, board) {
      const art = /** @type {HTMLElement} */ (button.querySelector(":scope > canvas"));
      const fine = Boolean(board.texts || board.natives);
      art.style.visibility = fine ? "hidden" : "";
      painted = fine ? [button, screenImage(board, CELL * scale.factor * devicePixelRatio)] : null;
      if (!fine) canvas.remove();
      else if (canvas.parentElement !== button) art.after(canvas);
      again();
    },
  };
}

/**
 * A canvas of the grid of 1 px in a button, showing one of its frames: the drawings of the desk, or the small ones
 * where onScreen() takes them. lay(button, x, y) puts the middle of the drawing at x, y px of the button, as drawn or at
 * whole screen px (pecaNaTela of v0.7.0); again() lays it there once more, after the scale of the desk changed.
 * show(frame) paints a frame, as contextrestored does with the one shown.
 * @param {readonly Drawing[]} large
 * @param {readonly Drawing[]} small
 */
function fine(large, small) {
  const canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = FINE_CANVAS;
  const pen = /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d"));
  let frames = large;
  let shown = 0;
  /** @type {[HTMLElement, number, number] | null} */
  let place = null;
  /** @param {number} frame */
  const show = (frame) => {
    shown = frame;
    pen.putImageData(imageOf(frames[frame]), 0, 0);
  };
  /**
   * @param {HTMLElement} button
   * @param {number} x
   * @param {number} y
   */
  const lay = (button, x, y) => {
    place = [button, x, y];
    const { ratio, small: smaller, times } = onScreen();
    frames = smaller ? small : large;
    const width = frames[0].rows[0].length, height = frames[0].rows.length;
    canvas.width = width + slack(width, times, ratio);
    canvas.height = height + slack(height, times, ratio);
    if (times) layAt(canvas, button, x, y, times * width, times * height, times);
    else Object.assign(canvas.style, { left: `${x - width / 2}px`, top: `${y - height / 2}px`, width: "", height: "" });
    show(shown);
  };
  canvas.addEventListener("contextrestored", () => show(shown));
  return { canvas, lay, again: () => place && lay(...place), show };
}

/**
 * A footswitch, released; press() shows it pressed, and lift() released again, at once when `now` and else once it has
 * been pressed for PRESS_MS.
 */
function footswitch() {
  const piece = fine([RELEASED, PRESSED], [SMALL_RELEASED, SMALL_PRESSED]);
  let since = 0;
  let timer = 0;
  return {
    ...piece,
    press() {
      clearTimeout(timer);
      since = performance.now();
      piece.show(1);
    },
    /** @param {boolean} now */
    lift(now) {
      const left = now ? 0 : PRESS_MS - (performance.now() - since);
      timer = setTimeout(() => piece.show(0), left);
    },
  };
}

/**
 * @param {HTMLElement} root
 * @param {() => readonly VoiceVoiceEffectOption[]} effects
 */
export function dress(root, effects) {
  if (!root.closest(".desk")) return;
  /** @type {WeakMap<HTMLButtonElement, string>} */
  const drawn = new WeakMap();
  /** @type {WeakMap<HTMLButtonElement, Footswitch>} */
  const feet = new WeakMap();
  /** @type {WeakMap<HTMLButtonElement, Faces>} */
  const facesOf = new WeakMap();
  /** @type {WeakMap<HTMLButtonElement, Screen>} */
  const screens = new WeakMap();
  /** @type {Set<Footswitch>} */
  const down = new Set();
  let hovered = "";
  let out = false;
  let blinking = 0;

  /**
   * What the pedal shows, read from its display and its voices in the piece.
   * @param {HTMLButtonElement} button
   * @returns {Shown}
   */
  function shownBy(button) {
    const box = /** @type {HTMLElement} */ (button.parentElement);
    const readout = /** @type {HTMLElement} */ (box.querySelector(".display"));
    const voices = /** @type {NodeListOf<HTMLElement>} */ (box.querySelectorAll("[data-voice]"));
    return {
      step: readout.dataset.step ?? "",
      text: readout.textContent ?? "",
      blocks: readout.querySelectorAll("i").length,
      lit: readout.querySelectorAll("[data-on]").length,
      out,
      voices: [...voices].map((voice) => [voice.dataset.voice ?? "", voice.getAttribute("aria-pressed") === "true"]),
      hovered,
    };
  }

  function blink() {
    const says = Boolean(root.querySelector('.display[data-step="say"]')) && !reducedMotion.matches;
    if (says === Boolean(blinking)) return;
    clearInterval(blinking);
    out = false;
    blinking = says ? setInterval(() => {
      const art = root.querySelector(`button[value="${PEDAL}"] > canvas[data-drawn]`);
      if (document.hidden || !art?.checkVisibility()) return;
      out = !out;
      update();
    }, BLINK_MS) : 0;
  }

  function update() {
    blink();
    const looks = new Map(effects().map((each) => [each.id, each.look]));
    for (const button of /** @type {NodeListOf<HTMLButtonElement>} */ (root.querySelectorAll("button"))) {
      const look = looks.get(button.value), name = button.firstChild?.textContent ?? "";
      const on = button.getAttribute("aria-pressed") === "true", shown = button.value === PEDAL ? shownBy(button) : null;
      const ratio = scale.factor * devicePixelRatio;
      const drawnAs = [look?.enamel, look?.icon, name, on, JSON.stringify(shown), ratio].join();
      if (!look || drawn.get(button) === drawnAs) continue;
      drawn.set(button, drawnAs);
      const enamel = [1, 3, 5].map((at) => parseInt(look.enamel.slice(at, at + 2), 16));
      const foot = feet.get(button) ?? footswitch();
      feet.set(button, foot);
      const screen = screens.get(button) ?? screenCanvas();
      screens.set(button, screen);
      if (shown) {
        const faces = facesOf.get(button) ?? fine([TWO_FACES], [SMALL_FACES]);
        facesOf.set(button, faces);
        paint(button, voiceChanger(button, name, enamel, on, seedOf(button.value), shown, foot, faces, screen));
        if (faces.canvas.parentElement !== button) button.append(faces.canvas);
      } else {
        button.style.setProperty("--rows", String(ROWS));
        const icon = Object.hasOwn(ICONS, look.icon) ? ICONS[look.icon] : GENERIC;
        paint(button, stompbox(button, name, enamel, icon, on, seedOf(button.value), foot, screen));
      }
      if (foot.canvas.parentElement !== button) button.append(foot.canvas);
    }
  }

  /** @param {EventTarget | null} target */
  function hover(target) {
    hovered = (target instanceof Element && target.closest("[data-voice]")?.getAttribute("data-voice")) || "";
    update();
  }

  new MutationObserver(update).observe(root, { subtree: true, childList: true, attributeFilter: ["aria-pressed"] });
  addEventListener("resize", () => {
    update();
    for (const button of root.querySelectorAll("button")) {
      feet.get(button)?.again();
      facesOf.get(button)?.again();
      screens.get(button)?.again();
    }
  });
  root.addEventListener("pointerover", (event) => hover(event.target));
  root.addEventListener("pointerout", (event) => hover(event.relatedTarget));
  reducedMotion.addEventListener("change", update);
  root.addEventListener("pointerdown", (event) => {
    const button = event.target instanceof Element ? event.target.closest("button") : null;
    const foot = button && feet.get(button);
    if (!foot) return;
    foot.press();
    down.add(foot);
  });
  for (const type of ["pointerup", "pointercancel"]) {
    document.addEventListener(type, () => {
      for (const foot of down) foot.lift(type === "pointercancel");
      down.clear();
    });
  }
  update();
}
