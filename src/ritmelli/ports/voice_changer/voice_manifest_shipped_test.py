from ritmelli.ports.voice_changer.voice_manifest import shipped


def test_the_manifest_of_the_package_reads_and_has_a_voice() -> None:
    assert shipped().voices
