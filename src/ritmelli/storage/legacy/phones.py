from ritmelli.kernel.codec import Json

OLD_NAMES = {
    "id": "id",
    "hash": "key_hash",
    "nome": "name",
    "desde": "since",
    "visto": "seen",
}


def rows(phones: Json, /) -> list[dict[str, Json]] | None:
    if not isinstance(phones, list):
        return None
    return [
        {OLD_NAMES.get(name, name): value for name, value in phone.items()}
        for phone in phones
        if isinstance(phone, dict)
        and all(isinstance(phone.get(old), str) for old in OLD_NAMES)
    ]
