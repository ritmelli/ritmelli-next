from ritmelli.features.pairing.pair import Pair
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.ports.secret.effects import Draw
from ritmelli.testing import run

ANDROID = "Mozilla/5.0 (Linux; Android 14) Chrome/120 Mobile Safari"
DEVICES = {
    "(iPad; CPU OS 17 like Mac OS X) CriOS/120 Safari": "iPad · Chrome",
    "(Windows NT 10.0) Chrome/120 Safari Edg/120": "Windows · Edge",
    "(Macintosh; Mac OS X 10_15) Firefox/120": "Mac · Firefox",
    "(X11; Linux x86_64) Chrome/120 Safari OPR/106": "Linux · Opera",
    "(Android 14) SamsungBrowser/23 Chrome/115 Safari": "Android · Samsung Internet",
    "(iPhone; CPU iPhone OS 17 like Mac OS X) FxiOS/120 Safari": "iPhone · Firefox",
    "(iPhone; CPU iPhone OS 17_0 like Mac OS X) Safari/604": "iPhone · Safari",
    "(Linux; Android 14) Chrome/120 Mobile Safari EdgA/120": "Android · Edge",
    "Dalvik/2.1.0 (Linux; U; Android 14)": "Android",
    "(X11; CrOS x86_64 14541.0.0) Chrome/120 Safari/537": "Chrome",
}


def test_the_right_code_with_spaces_draws_a_key_named_for_the_phone() -> None:
    start = PairingState(code="123456", misses=2)
    assert run(start, Pair("123 456", ANDROID)) == Outcome(
        State().put(PairingState()), reply_on=Draw("key", "Android · Chrome")
    )
    named = {each: run(start, Pair("123456", each)).reply_on for each in DEVICES}
    assert named == {each: Draw("key", name) for each, name in DEVICES.items()}


def test_the_fifth_miss_burns_the_code_and_then_even_the_right_one_is_blocked() -> None:
    blocked, invalid = Rejected("pairing.blocked"), Rejected("pairing.invalid")
    missed = State().put(PairingState(code="123456", misses=4))
    burned = State().put(PairingState(burned=True, misses=5))
    start = PairingState(code="123456", misses=3)
    assert run(start, Pair("١٢٣٤٥٦")) == Outcome(missed, rejected=invalid)
    assert run(missed, Pair("000000")) == Outcome(burned, rejected=blocked)
    assert run(burned, Pair("123456")) == Outcome(burned, rejected=blocked)


def test_five_tries_with_no_code_to_match_count_no_miss() -> None:
    start = State().put(PairingState())
    state = start
    for _ in range(4):
        state = run(state, Pair("123456")).state
    assert run(state, Pair("123456")) == Outcome(
        start, rejected=Rejected("pairing.invalid")
    )
