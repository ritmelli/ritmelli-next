"""The slots of each microphone: the filter goes on, and the original comes back.

The filter takes two slots, and Windows uses one. The EFX list runs for every stream,
raw included; a driver with no processing modes reads only the LFX. A vendor MFX that
covers the raw mode gives its last place to a host, which runs the vendor APO inside
it: Windows takes an echo canceller only as the last MFX.
"""

from __future__ import annotations  # touched

import contextlib  # touched
import itertools  # touched
import sys  # touched
from collections.abc import Callable, Iterator  # touched
from typing import Any  # touched

from ritmelli.machine.installed import (
    ANY_NODE,
    APO_KEY,
    ASSOCIATION,
    CAPTURE_KEY,
    COPY_VERSION,
    CREATED_SLOTS,
    EFX,
    EFX_LIST,
    EFX_MODES,
    ENHANCEMENTS_OFF,
    FILTER_CLSID,
    HOST_CLSIDS,
    HOSTED,
    LFX,
    MFX,
    MFX_LIST,
    MFX_MODES,
    MISSING,
    MODE_DEFAULT,
    MODE_RAW,
    NO_ENHANCEMENTS,
    OUR_CLSIDS,
    SAVED_KEY,
    SAVED_SLOTS,
    SAVED_VERSION,
    SFX,
)  # touched

if sys.platform == "win32":
    import winreg  # touched

NAME = "{a45c254e-df1c-4efd-8020-67d146a850e0},2"  # touched
DEVICE = "{b3f8fa53-0004-438e-9003-51a46e139bfc},6"  # touched
NOT_PRESENT = 4  # touched


class LeftOut(OSError):
    """A microphone the mic setup leaves out with no error: it has no Properties, or
    it left the PC and Windows does not let us create its FxProperties."""


def _open(path: str, access: int) -> winreg.HKEYType:
    return winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, access)  # touched


def _create(path: str, access: int) -> winreg.HKEYType:
    return winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, path, 0, access)  # touched


def _read(key: winreg.HKEYType, name: str) -> tuple[Any, int] | None:
    try:
        return winreg.QueryValueEx(key, name)  # touched
    except OSError:
        return None  # touched


def _get(key: winreg.HKEYType, name: str, default: Any) -> Any:
    return default if (value := _read(key, name)) is None else value[0]  # touched


def _upper(key: winreg.HKEYType, name: str) -> list[str]:
    return [str(clsid).upper() for clsid in _get(key, name, [])]  # touched


def _each[T](enum: Callable[[Any, int], T], key: winreg.HKEYType) -> Iterator[T]:
    for index in itertools.count():
        try:
            item = enum(key, index)  # touched
        except OSError:
            return  # touched
        yield item  # touched


def ours(fx: winreg.HKEYType) -> bool:
    """The filter or a host is on some slot of these FxProperties."""
    singles = [str(_get(fx, name, "")).upper() for name in (LFX, SFX, EFX)]  # touched
    lists = _upper(fx, EFX_LIST) + _upper(fx, MFX_LIST)  # touched
    return FILTER_CLSID in singles or any(clsid in OUR_CLSIDS for clsid in lists)  # touched


def has_filter(endpoint: str) -> bool:
    try:
        with _open(rf"{CAPTURE_KEY}\{endpoint}\FxProperties", winreg.KEY_READ) as fx:
            return ours(fx)  # touched
    except OSError:
        return False  # touched


def microphones(active_only: bool = False) -> list[tuple[str, str, str]]:
    """The id, name and device of each microphone. Without active_only, also the
    disabled and unplugged ones: the filter is on them when they come back."""
    found: list[tuple[str, str, str]] = []  # touched
    with contextlib.suppress(OSError), _open(CAPTURE_KEY, winreg.KEY_READ) as root:
        for endpoint in _each(winreg.EnumKey, root):
            with contextlib.suppress(OSError):
                with winreg.OpenKey(root, endpoint) as key:
                    if active_only and _get(key, "DeviceState", 0) != 1:
                        continue  # touched
                with winreg.OpenKey(root, endpoint + r"\Properties") as props:
                    name, device = _get(props, NAME, "?"), _get(props, DEVICE, "?")  # touched
                found.append((endpoint, str(name), str(device)))  # touched
    return found  # touched


def _gone(base: str) -> bool:
    """The microphone left the PC, and has no FxProperties."""
    try:
        with _open(base, winreg.KEY_READ) as key:
            state, kind = winreg.QueryValueEx(key, "DeviceState")  # touched
    except OSError:
        return False  # touched
    if kind != winreg.REG_DWORD or state & 0xF != NOT_PRESENT:
        return False  # touched
    try:
        with _open(base + r"\FxProperties", winreg.KEY_READ):
            return False  # touched
    except FileNotFoundError:
        return True  # touched
    except OSError:
        return False  # touched


def _open_fx(base: str) -> winreg.HKEYType:
    try:
        return _create(base + r"\FxProperties", winreg.KEY_READ | winreg.KEY_SET_VALUE)  # touched
    except PermissionError as error:
        if not _gone(base):
            raise  # touched
        raise LeftOut(*error.args) from error  # touched


def _save(fx: winreg.HKEYType, saved: winreg.HKEYType, off: int) -> None:
    for name in SAVED_SLOTS:
        if (value := _read(fx, name)) is None:
            with contextlib.suppress(OSError):
                winreg.DeleteValue(saved, name)  # touched
        else:
            winreg.SetValueEx(saved, name, 0, value[1], value[0])  # touched
    winreg.SetValueEx(saved, ENHANCEMENTS_OFF, 0, winreg.REG_DWORD, 1 if off else 0)  # touched
    missing = [name for name in CREATED_SLOTS if _read(fx, name) is None]  # touched
    winreg.SetValueEx(saved, MISSING, 0, winreg.REG_MULTI_SZ, missing)  # touched


def _put_efx(fx: winreg.HKEYType) -> bool:
    """Ours on the LFX and last on the EFX list, the vendor single EFX first on it,
    with the DEFAULT and RAW modes. True when something changed."""
    changed = str(_get(fx, LFX, "")).upper() != FILTER_CLSID  # touched
    if changed:
        winreg.SetValueEx(fx, LFX, 0, winreg.REG_SZ, FILTER_CLSID)  # touched
    efx = [str(c) for c in _get(fx, EFX_LIST, []) if str(c).upper() != FILTER_CLSID]  # touched
    single = str(_get(fx, EFX, ""))  # touched
    if single and single.upper() not in [FILTER_CLSID, *(c.upper() for c in efx)]:
        efx.insert(0, single)  # touched
    if single:
        winreg.DeleteValue(fx, EFX)  # touched
    if _upper(fx, EFX_LIST) != [c.upper() for c in [*efx, FILTER_CLSID]]:
        winreg.SetValueEx(fx, EFX_LIST, 0, winreg.REG_MULTI_SZ, [*efx, FILTER_CLSID])  # touched
        changed = True  # touched
    modes, have = [str(m) for m in _get(fx, EFX_MODES, [])], _upper(fx, EFX_MODES)  # touched
    if missing := [m for m in (MODE_DEFAULT, MODE_RAW) if m not in have]:
        winreg.SetValueEx(fx, EFX_MODES, 0, winreg.REG_MULTI_SZ, modes + missing)  # touched
        changed = True  # touched
    return changed  # touched


def _unhosted(clsid: str) -> str | None:
    """The vendor MFX that a host runs, or the CLSID itself when it is no host."""
    if clsid.upper() not in HOST_CLSIDS:
        return clsid  # touched
    slot = HOST_CLSIDS.index(clsid.upper())  # touched
    with _open(SAVED_KEY, winreg.KEY_READ) as root:
        return _get(root, f"{HOSTED}{slot}", None)  # touched


def _host_slot(vendor: str) -> int | None:
    """The host that runs this vendor MFX: the one that already does, or the first
    free one, with the APO registration of the vendor but its name. None when all are
    taken."""
    with _create(SAVED_KEY, winreg.KEY_ALL_ACCESS) as root:
        hosted = [_get(root, f"{HOSTED}{n}", None) for n in range(len(HOST_CLSIDS))]  # touched
        upper = [str(h).upper() if h else h for h in hosted]  # touched
        if vendor.upper() in upper:
            slot = upper.index(vendor.upper())  # touched
        elif None in hosted:
            slot = hosted.index(None)  # touched
            winreg.SetValueEx(root, f"{HOSTED}{slot}", 0, winreg.REG_SZ, vendor)  # touched
        else:
            return None  # touched
    try:
        source = _open(rf"{APO_KEY}\{vendor}", winreg.KEY_READ)  # touched
    except OSError:
        return slot  # touched
    host = rf"{APO_KEY}\{HOST_CLSIDS[slot]}"  # touched
    with source, _create(host, winreg.KEY_ALL_ACCESS) as target:
        for name, value, kind in _each(winreg.EnumValue, source):
            if name.lower() not in ("friendlyname", "copyright"):
                winreg.SetValueEx(target, name, 0, kind, value)  # touched
    return slot  # touched


def _put_mfx(fx: winreg.HKEYType) -> bool:
    """A vendor MFX that covers the DEFAULT and RAW modes gives its last place to the
    host that runs it. Without one, without RAW or without a free host, the list is
    the vendor's. True when something changed."""
    current = [str(c) for c in _get(fx, MFX_LIST, [])]  # touched
    vendor = [c for c in map(_unhosted, current) if c and c.upper() not in OUR_CLSIDS]  # touched
    single = str(_get(fx, MFX, ""))  # touched
    single = "" if single.upper() in OUR_CLSIDS else single  # touched
    modes = _upper(fx, MFX_MODES)  # touched
    use = MODE_DEFAULT in modes and MODE_RAW in modes and bool(vendor or single)  # touched
    if changed := use and bool(single):
        if single.upper() not in [c.upper() for c in vendor]:
            vendor.insert(0, single)  # touched
        winreg.DeleteValue(fx, MFX)  # touched
    slot = _host_slot(vendor[-1]) if use else None  # touched
    new = vendor if slot is None else [*vendor[:-1], HOST_CLSIDS[slot]]  # touched
    if [c.upper() for c in new] != [c.upper() for c in current]:
        if new:
            winreg.SetValueEx(fx, MFX_LIST, 0, winreg.REG_MULTI_SZ, new)  # touched
        else:
            winreg.DeleteValue(fx, MFX_LIST)  # touched
        changed = True  # touched
    return changed  # touched


def put_on(endpoint: str) -> bool:
    """Puts the filter on the microphone, and saves its original when ours is not on
    it yet: saved again, ours would become the original. Turns the audio enhancements
    on, since without them no effect loads. True when something changed."""
    base = rf"{CAPTURE_KEY}\{endpoint}"  # touched
    try:
        props = _open(base + r"\Properties", winreg.KEY_READ)  # touched
    except FileNotFoundError as error:
        raise LeftOut(*error.args) from error  # touched
    with props:
        off = _get(props, NO_ENHANCEMENTS, 0)  # touched
    access = winreg.KEY_ALL_ACCESS  # touched
    with _open_fx(base) as fx, _create(rf"{SAVED_KEY}\{endpoint}", access) as saved:
        if changed := not ours(fx):
            _save(fx, saved, off)  # touched
        winreg.SetValueEx(saved, COPY_VERSION, 0, winreg.REG_DWORD, SAVED_VERSION)  # touched
        changed |= _put_efx(fx)  # touched
        changed |= _put_mfx(fx)  # touched
        if _read(fx, ASSOCIATION) is None:
            winreg.SetValueEx(fx, ASSOCIATION, 0, winreg.REG_SZ, ANY_NODE)  # touched
            changed = True  # touched
    if off:
        with _open(base + r"\Properties", winreg.KEY_SET_VALUE) as props:
            winreg.SetValueEx(props, NO_ENHANCEMENTS, 0, winreg.REG_DWORD, 0)  # touched
    return changed or bool(off)  # touched


def give_back(endpoint: str) -> bool:
    """Puts back the saved original of the microphone, its slots and enhancements, and
    deletes the copy. False when nothing was saved."""
    base, saved_path = rf"{CAPTURE_KEY}\{endpoint}", rf"{SAVED_KEY}\{endpoint}"  # touched
    try:
        saved = _open(saved_path, winreg.KEY_READ)  # touched
    except OSError:
        return False  # touched
    access = winreg.KEY_READ | winreg.KEY_SET_VALUE  # touched
    with saved, _open(base + r"\FxProperties", access) as fx:
        missing = _get(saved, MISSING, [])  # touched
        for name in SAVED_SLOTS:
            if (value := _read(saved, name)) is not None:
                winreg.SetValueEx(fx, name, 0, value[1], value[0])  # touched
            elif name in missing:
                with contextlib.suppress(OSError):
                    winreg.DeleteValue(fx, name)  # touched
        off = _get(saved, ENHANCEMENTS_OFF, 0)  # touched
    if off:
        with _open(base + r"\Properties", winreg.KEY_SET_VALUE) as props:
            winreg.SetValueEx(props, NO_ENHANCEMENTS, 0, winreg.REG_DWORD, 1)  # touched
    winreg.DeleteKey(winreg.HKEY_LOCAL_MACHINE, saved_path)  # touched
    return True  # touched


def forget_hosts() -> None:
    """With the filter on no microphone, the host slots leave the registry."""
    with contextlib.suppress(OSError), _open(SAVED_KEY, winreg.KEY_ALL_ACCESS) as root:
        for slot in range(len(HOST_CLSIDS)):
            with contextlib.suppress(OSError):
                winreg.DeleteValue(root, f"{HOSTED}{slot}")  # touched


def _delete_tree(path: str) -> None:
    try:
        with _open(path, winreg.KEY_ALL_ACCESS) as key:
            subkeys = list(_each(winreg.EnumKey, key))  # touched
    except OSError:
        return  # touched
    for name in subkeys:
        _delete_tree(rf"{path}\{name}")  # touched
    with contextlib.suppress(OSError):
        winreg.DeleteKey(winreg.HKEY_LOCAL_MACHINE, path)  # touched


def remove_com() -> None:
    """The keys DllUnregisterServer deletes, without loading the DLL."""
    for clsid in OUR_CLSIDS:
        _delete_tree(rf"SOFTWARE\Classes\CLSID\{clsid}")  # touched
        _delete_tree(rf"{APO_KEY}\{clsid}")  # touched
