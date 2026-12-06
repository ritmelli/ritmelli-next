from ritmelli.features.library.state import LibraryState, VideoLoudness


def loudness_for(
    library: LibraryState, ref: str, lufs: float, /
) -> tuple[VideoLoudness, ...]:
    others = (each for each in library.loudness if each.ref != ref)
    return (*others, VideoLoudness(ref, round(lufs, 1)))
