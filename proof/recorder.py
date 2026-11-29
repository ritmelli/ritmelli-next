import importlib.abc
import json
import os
import subprocess
import sys

LOG = os.environ["PROOF_LOG"]
SOUND = (
    "query_hostapis",
    "query_devices",
    "RawInputStream",
    "RawOutputStream",
    "InputStream",
    "OutputStream",
    "RawStream",
    "Stream",
)


def note(kind, what):
    line = json.dumps([os.environ.get("PYTEST_CURRENT_TEST", ""), kind, what])
    with open(LOG, "a", encoding="utf-8") as out:
        out.write(line + "\n")


real_init = subprocess.Popen.__init__


def init(self, args, *rest, **options):
    shown = args if isinstance(args, (str, bytes)) else [os.fspath(a) for a in args]
    note("subprocess", shown)
    real_init(self, args, *rest, **options)


subprocess.Popen.__init__ = init


def wrap(module):
    for name in SOUND:
        real = getattr(module, name)

        def call(*args, _real=real, _name=name, **options):
            note("sounddevice", [_name, options.get("device")])
            return _real(*args, **options)

        setattr(module, name, call)


class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name != "sounddevice":
            return None
        for finder in sys.meta_path:
            if finder is self or not hasattr(finder, "find_spec"):
                continue
            spec = finder.find_spec(name, path, target)
            if spec is not None:
                break
        else:
            return None
        real_exec = spec.loader.exec_module

        def exec_module(module):
            note("sounddevice", ["import", spec.origin])
            real_exec(module)
            wrap(module)

        spec.loader.exec_module = exec_module
        return spec


sys.meta_path.insert(0, Finder())
