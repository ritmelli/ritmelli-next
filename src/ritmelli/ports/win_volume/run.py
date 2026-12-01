import ctypes
from ctypes import POINTER, Structure, c_uint, c_uint64, c_void_p, c_wchar_p
from functools import cache
from types import SimpleNamespace
from typing import Any, NamedTuple

from ritmelli.kernel import Emit, runs
from ritmelli.ports.win_volume.com import enter_com
from ritmelli.ports.win_volume.effects import SetMicVolume

RENDER = 0
CAPTURE = 1
ACTIVE = 1
MULTIMEDIA = 1
READ = 0
ENUMERATOR = "{BCDE0395-E52F-467C-8E3D-C4579291692E}"


class Devices(NamedTuple):
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    default_input: str | None
    default_output: str | None


@runs(SetMicVolume, rail="devices")
def set_mic_volume(_effect: SetMicVolume, _emit: Emit, /) -> None:
    raise RuntimeError("the sound is not started")


@cache
def core_audio() -> SimpleNamespace:
    from ctypes import HRESULT

    from comtypes import COMMETHOD, GUID, STDMETHOD, IUnknown

    class PropertyKey(Structure):
        _fields_ = [("fmtid", GUID), ("pid", c_uint)]

    class PropVariant(Structure):
        _fields_ = [("head", c_uint64), ("text", c_wchar_p), ("tail", c_void_p)]

    made: dict[str, Any] = {}

    def interface(name: str, iid: str, *methods: Any) -> type[Any]:
        made[name] = type(name, (IUnknown,), {"_iid_": GUID(iid), "_methods_": methods})
        return made[name]

    def method(name: str, *takes: type[Any], gives: type[Any]) -> Any:
        taken: list[tuple[list[str], type[Any]]] = [([], each) for each in takes]
        return COMMETHOD([], HRESULT, name, *taken, (["out"], POINTER(gives)))

    store = interface(
        "IPropertyStore",
        "{886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99}",
        STDMETHOD(HRESULT, "GetCount"),
        STDMETHOD(HRESULT, "GetAt"),
        method("GetValue", POINTER(PropertyKey), gives=PropVariant),
    )
    device = interface(
        "IMMDevice",
        "{D666063F-1587-4E43-81F1-B948E807363F}",
        STDMETHOD(HRESULT, "Activate"),
        method("OpenPropertyStore", c_uint, gives=POINTER(store)),
        method("GetId", gives=c_wchar_p),
    )
    collection = interface(
        "IMMDeviceCollection",
        "{0BD7A1BE-7A1A-44DB-8397-CC5392387B5E}",
        method("GetCount", gives=c_uint),
        method("Item", c_uint, gives=POINTER(device)),
    )
    interface(
        "IMMDeviceEnumerator",
        "{A95664D2-9614-4F35-A746-DE8DB63617E6}",
        method("EnumAudioEndpoints", c_uint, c_uint, gives=POINTER(collection)),
        method("GetDefaultAudioEndpoint", c_uint, c_uint, gives=POINTER(device)),
    )
    friendly_name = PropertyKey(GUID("{A45C254E-DF1C-4EFD-8020-67D146A850E0}"), 14)
    return SimpleNamespace(**made, friendly_name=friendly_name)


def _enumerator() -> Any:
    from comtypes import GUID, CoCreateInstance

    return CoCreateInstance(GUID(ENUMERATOR), core_audio().IMMDeviceEnumerator)


def _name(device: Any) -> str:
    value = device.OpenPropertyStore(READ).GetValue(core_audio().friendly_name)
    name: str | None = value.text
    ctypes.windll.ole32.PropVariantClear(ctypes.byref(value))
    return name or ""


def _active(enumerator: Any, flow: int) -> list[Any]:
    found = enumerator.EnumAudioEndpoints(flow, ACTIVE)
    return [found.Item(index) for index in range(found.GetCount())]


def _default(enumerator: Any, flow: int) -> str | None:
    from _ctypes import COMError

    try:
        name = _name(enumerator.GetDefaultAudioEndpoint(flow, MULTIMEDIA))
    except COMError:
        return None
    return name


def _devices(enumerator: Any) -> Devices:
    return Devices(
        inputs=tuple(map(_name, _active(enumerator, CAPTURE))),
        outputs=tuple(map(_name, _active(enumerator, RENDER))),
        default_input=_default(enumerator, CAPTURE),
        default_output=_default(enumerator, RENDER),
    )


def _capture_names(enumerator: Any) -> dict[str, str]:
    return {
        device.GetId().rpartition(".")[2].lower(): _name(device)
        for device in _active(enumerator, CAPTURE)
    }


def devices() -> Devices:
    enter_com()
    return _devices(_enumerator())


def capture_names() -> dict[str, str]:
    enter_com()
    return _capture_names(_enumerator())
