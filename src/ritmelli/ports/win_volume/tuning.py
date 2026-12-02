from ritmelli.kernel import Constant

MIC_VOLUME_S = Constant(
    0.3,
    "s",
    why="A level asked in the app reaches Windows, and a level set in Windows reaches "
    "the app, within this time.",
)
