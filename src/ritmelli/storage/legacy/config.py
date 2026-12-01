from ritmelli.kernel.codec import Json

VOLUMES = {
    "vol": "mix.volume",
    "mon_vol": "mix.monitor_volume",
    "voice_mon_vol": "voice.monitor_volume",
}
SWITCHES = {
    "monitor_on": "mix.monitor",
    "volume_auto": "mix.auto_level",
    "auto": "autoplay.on",
    "boas_vindas": "window.welcome_seen",
}
DEVICES = {"mic": "devices.chosen_mic", "monitor": "devices.chosen_headphones"}


def values(data: Json, /) -> dict[str, float | bool | str] | None:
    if not isinstance(data, dict):
        return None
    found: dict[str, float | bool | str] = {}
    for old, name in VOLUMES.items():
        level = data.get(old)
        if isinstance(level, int | float) and not isinstance(level, bool):
            found[name] = max(0.0, min(1.0, level))
    for old, name in SWITCHES.items():
        if isinstance(on := data.get(old), bool):
            found[name] = on
    for old, name in DEVICES.items():
        if isinstance(device := data.get(old), str):
            found[name] = device
    if isinstance(choice := data.get("metricas"), bool):
        text = data.get("metricas_texto")
        found["telemetry.choice"] = "on" if choice else "off"
        found["telemetry.text_version"] = (
            str(max(1, text)) if isinstance(text, int) else "1"
        )
    return found
