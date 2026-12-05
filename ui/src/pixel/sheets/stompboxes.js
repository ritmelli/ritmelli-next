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
 * Every stompbox is ROWS rows high, the 222 px of the stompbox of v0.7.0 with its icon and its footswitch: the sheet
 * puts them in --rows, and where the canvas shows, the piece.css sets the minimum height from them. The icon, the
 * name, the LED and the footswitch sit at the rows of v0.7.0, from the top. The shadow of v0.7.0 fell below its 222
 * px, so here the wall and the lower screws sit two rows higher. A taller stompbox has more enamel under the footswitch.
 * The footswitch is in the grid of 1 px, as v0.7.0 drew it over its cells of 2 px: a canvas of its own, one pixel to
 * a CSS px, after the canvas of the stompbox in the button. The sheet puts it under the LED and paints it each time the
 * engine paints the stompbox, so it moves with the cells and comes back when the browser gives the canvases back blank.
 * Its cap goes down from the press until the release, and for PRESS_MS at least, so a quick tap still shows it.
 * The voice changer pedal and an effect with no look keep their button as it is.
 * dress(root, effects) draws on the desk only, and again when a stompbox turns on or off or the list of effects
 * changes.
 * The canvas holds no cell past the button, so a stompbox leaves its last column and its last two rows to its shadow.
 */

import { CELL, OUTLINE, dot, paint, rgb } from "../engine.js";

/** @import { Brush, Sheet } from "../engine.js" */
/** @import { VoiceVoiceEffectOption } from "../../contract.js" */
/** @typedef {readonly number[]} Tone */
/** @typedef {[text: string, x: number, top: number]} Line */
/** @typedef {[x: number, y: number, width: number, height: number]} Box */
/**
 * A drawing in pixels: each letter of a row is the color of the palette at its place in the alphabet, a for the
 * first, and a dot is no color.
 * @typedef {{palette: readonly string[], rows: readonly string[]}} Drawing
 */
/** @typedef {ReturnType<typeof footswitch>} Footswitch */

const PEDAL = "voice-changer";
const ROWS = 111;
const ICON_TOP = 7;
const ICON_BOTTOM = 40;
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
const CREAM = rgb(248, 236, 208);
const FELT_SHADOW = rgb(12, 5, 2, 128);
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
const FOOT_CANVAS = "position: absolute; pointer-events: none; image-rendering: pixelated";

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

/** @param {Tone} tone */
const rgbOf = (tone) => rgb(tone[0], tone[1], tone[2]);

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

/** @param {string} letter */
const glyph = (letter) => (Object.hasOwn(LETTERS, letter) ? LETTERS[letter] : LETTERS[" "]);

/** @param {readonly string[]} rows */
const accented = (rows) => rows.length - CAP === ACCENT;

/** @param {string} letter */
function advance(letter) {
  const rows = glyph(letter), from = accented(rows) ? ACCENT : 0;
  return Math.max(0, ...rows.slice(from, from + CAP).map((row) => row.lastIndexOf("#") + 1)) || rows[0].length;
}

/** @param {string} text */
const widthOf = (text) => Math.max(0, [...text].reduce((cells, letter) => cells + advance(letter) + 1, -1));

/**
 * The cells of a text whose capitals start at the row top.
 * @param {string} text
 * @param {number} x0
 * @param {number} top
 */
function cellsOf(text, x0, top) {
  /** @type {[number, number][]} */
  const cells = [];
  let x = x0;
  for (const letter of text) {
    const rows = glyph(letter), y0 = top - (accented(rows) ? ACCENT : 0);
    rows.forEach((row, j) => {
      for (let i = 0; i < row.length; i++) if (row[i] === "#") cells.push([x + i, y0 + j]);
    });
    x += advance(letter) + 1;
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
      const parts = split(at), wide = Math.max(...parts.map(widthOf));
      if (parts.every(Boolean) && wide <= room && wide < widest) [best, widest] = [parts, wide];
    }
    if (best) return best;
  }
  return [bare(upper)];
}

/**
 * The box of an icon: in the middle of the stompbox, centered on the rows from ICON_TOP to ICON_BOTTOM, or from ICON_TOP
 * down when it is taller.
 * @param {Drawing} icon
 * @param {number} width
 * @returns {Box}
 */
function iconBox(icon, width) {
  const w = icon.rows[0].length, h = icon.rows.length;
  return [Math.round(width / 2 - w / 2), ICON_TOP + Math.max(0, Math.floor((ICON_BOTTOM - ICON_TOP - h) / 2)), w, h];
}

/**
 * The enamel with its corners cut in a stair of three cells, the outline, the light on the top and the left edges and
 * the dark on the others, the wall at the foot, and the shadow on the felt, one cell to the right and two below. The
 * enamel has no speckle in the box `smooth` and the cell around it, so the fine lines of the icon read on it.
 * @param {Brush} brush
 * @param {number} width
 * @param {number} height
 * @param {Tone} enamel
 * @param {number} seed
 * @param {Box} smooth
 */
function body(brush, width, height, enamel, seed, [sx, sy, sw, sh]) {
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
      let color;
      if (edge === 0 || ex + ey === 4) color = OUTLINE;
      else if (edge === 1 || ex + ey === 5) color = topLeft ? light : dim;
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
 * @param {Brush} brush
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
    for (const [x, y] of cellsOf(text, x0, top)) if (x >= 0 && x < W) letters.add(key(x, y));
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
  for (const k of block) if (!letters.has(k)) dot(brush, k % W, (k - (k % W)) / W, plate);
  for (const k of letters) dot(brush, k % W, (k - (k % W)) / W, CREAM);
}

/**
 * @param {string} name
 * @param {Tone} enamel
 * @param {Drawing} icon
 * @param {boolean} on
 * @param {number} seed
 * @param {Footswitch} foot
 * @returns {Sheet}
 */
function stompbox(name, enamel, icon, on, seed, foot) {
  return (brush) => {
    const width = brush.width - 1, height = brush.height - 2, middle = Math.round(width / 2), box = iconBox(icon, width);
    body(brush, width, height, enamel, seed, box);
    for (const [x, y] of [[3, 3], [width - 6, 3], [3, height - 10], [width - 6, height - 10]]) screw(brush, x, y);
    drawAt(brush, icon, box[0], box[1]);
    const shown = lines(name, width - 7);
    const placed = shown.map((text, k) => {
      /** @type {Line} */
      const line = [text, Math.round(width / 2 - widthOf(text) / 2), NAME_TOP[shown.length] + k * PITCH[shown.length]];
      return line;
    });
    const near = new Set(placed.flatMap(([text, x, y]) => cellsOf(text, x, y)).flatMap(([x, y]) =>
      [-2, -1, 0, 1, 2].flatMap((dy) => [-2, -1, 0, 1, 2].map((dx) => `${x + dx},${y + dy}`))));
    led(brush, middle - 4, LED_TOP, on, (x, y) => near.has(`${x},${y}`));
    nameplate(brush, placed, rgbOf(mix(enamel, OUTLINE_TONE, 0.5)));
    Object.assign(foot.canvas.style, { left: `${CELL * middle - FOOT / 2}px`, top: `${CELL * FOOT_TOP}px` });
    foot.draw();
  };
}

/** @type {readonly ImageData[] | undefined} */
let frames;

/**
 * The canvas of a footswitch, released; press() shows it pressed, and lift() released again, at once when `now` and
 * else once it has been pressed for PRESS_MS. draw() paints the frame it shows again, as on contextrestored.
 */
function footswitch() {
  const [released, pressed] = (frames ??= [RELEASED, PRESSED].map(pixels));
  const canvas = Object.assign(document.createElement("canvas"), { width: FOOT, height: FOOT });
  canvas.setAttribute("aria-hidden", "true");
  canvas.style.cssText = FOOT_CANVAS;
  const pen = /** @type {CanvasRenderingContext2D} */ (canvas.getContext("2d"));
  let since = 0;
  let timer = 0;
  let shown = released;
  /** @param {ImageData} frame */
  const show = (frame) => {
    shown = frame;
    pen.putImageData(frame, 0, 0);
  };
  canvas.addEventListener("contextrestored", () => show(shown));
  show(released);
  return {
    canvas,
    draw: () => show(shown),
    press() {
      clearTimeout(timer);
      since = performance.now();
      show(pressed);
    },
    /** @param {boolean} now */
    lift(now) {
      const left = now ? 0 : PRESS_MS - (performance.now() - since);
      timer = setTimeout(() => show(released), left);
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
  /** @type {Set<Footswitch>} */
  const down = new Set();
  function update() {
    const looks = new Map(effects().map((each) => [each.id, each.look]));
    for (const button of /** @type {NodeListOf<HTMLButtonElement>} */ (root.querySelectorAll("button"))) {
      const look = looks.get(button.value), name = button.firstChild?.textContent ?? "";
      const on = button.getAttribute("aria-pressed") === "true", drawnAs = [look?.enamel, look?.icon, name, on].join();
      if (!look || button.value === PEDAL || drawn.get(button) === drawnAs) continue;
      drawn.set(button, drawnAs);
      button.style.setProperty("--rows", String(ROWS));
      const enamel = [1, 3, 5].map((at) => parseInt(look.enamel.slice(at, at + 2), 16));
      const icon = Object.hasOwn(ICONS, look.icon) ? ICONS[look.icon] : GENERIC;
      const foot = feet.get(button) ?? footswitch();
      feet.set(button, foot);
      paint(button, stompbox(name, enamel, icon, on, seedOf(button.value), foot));
      if (foot.canvas.parentElement !== button) button.append(foot.canvas);
    }
  }
  new MutationObserver(update).observe(root, { subtree: true, childList: true, attributeFilter: ["aria-pressed"] });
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
