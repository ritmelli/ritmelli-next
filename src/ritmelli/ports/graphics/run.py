import ctypes
import itertools
import uuid

DXGI_ADAPTER_FLAG_SOFTWARE = 0x2
MICROSOFT = 0x1414
IID_IDXGI_FACTORY1 = uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le
RELEASE = 2
GET_DESC1 = 10
ENUM_ADAPTERS1 = 12


class AdapterDesc1(ctypes.Structure):
    _fields_ = [
        ("description", ctypes.c_wchar * 128),
        ("vendor_id", ctypes.c_uint),
        ("device_id", ctypes.c_uint),
        ("sub_sys_id", ctypes.c_uint),
        ("revision", ctypes.c_uint),
        ("dedicated_video_memory", ctypes.c_size_t),
        ("dedicated_system_memory", ctypes.c_size_t),
        ("shared_system_memory", ctypes.c_size_t),
        ("adapter_luid", ctypes.c_int64),
        ("flags", ctypes.c_uint),
    ]


def method(com: ctypes.c_void_p, slot: int) -> int:
    return ctypes.cast(com, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0][slot]


def adapters() -> list[tuple[str, int, int]]:
    enum_adapters1 = ctypes.WINFUNCTYPE(
        ctypes.c_long, ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p)
    )
    get_desc1 = ctypes.WINFUNCTYPE(
        ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(AdapterDesc1)
    )
    release = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
    factory = ctypes.c_void_p()
    ctypes.WinDLL("dxgi").CreateDXGIFactory1(IID_IDXGI_FACTORY1, ctypes.byref(factory))
    found: list[tuple[str, int, int]] = []
    try:
        for index in itertools.count():
            adapter = ctypes.c_void_p()
            enum = enum_adapters1(method(factory, ENUM_ADAPTERS1))
            if enum(factory, index, ctypes.byref(adapter)):
                break
            desc = AdapterDesc1()
            get_desc1(method(adapter, GET_DESC1))(adapter, ctypes.byref(desc))
            release(method(adapter, RELEASE))(adapter)
            found.append((desc.description, desc.flags, desc.vendor_id))
    finally:
        release(method(factory, RELEASE))(factory)
    return found


def real(flags: int, vendor: int) -> bool:
    return not flags & DXGI_ADAPTER_FLAG_SOFTWARE and vendor != MICROSOFT


def cards() -> list[str]:
    return [name for name, flags, vendor in adapters() if real(flags, vendor)]
