from ritmelli.features.voice.ops.options import options
from ritmelli.features.voice.state import VoiceEffectOption


def test_the_list_holds_each_effect_in_order_with_its_name_in_en_and_its_group() -> (
    None
):
    listed = options()
    assert (len(listed), listed[0], listed[-1]) == (
        12,
        VoiceEffectOption("radio-policia", "Police radio", "radio"),
        VoiceEffectOption("estourado", "Blown speaker", "personagem"),
    )
