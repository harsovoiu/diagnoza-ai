import os, sys, importlib, inspect, traceback, json
from typing import Optional, Callable

_PLUGIN_DIR = None
_PLUGINS = {}

def _get_plugin_dir():
    global _PLUGIN_DIR
    if _PLUGIN_DIR is None:
        _PLUGIN_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plugins")
        os.makedirs(_PLUGIN_DIR, exist_ok=True)
    return _PLUGIN_DIR

class PluginMeta:
    def __init__(self, name: str, path: str, module):
        self.name = name
        self.path = path
        self.module = module
        self.status = "loaded"
        self.error = ""
        self.hooks = {}

class PluginSystem:
    def __init__(self, controller=None):
        self._ctrl = controller
        self._dir = _get_plugin_dir()
        self._plugins = {}

    def discover(self) -> list:
        self._plugins = {}
        if not os.path.isdir(self._dir):
            return []
        for fname in sorted(os.listdir(self._dir)):
            if fname.endswith(".py") and not fname.startswith("_"):
                name = fname[:-3]
                fpath = os.path.join(self._dir, fname)
                try:
                    spec = importlib.util.spec_from_file_location(f"plugins.{name}", fpath)
                    if spec is None or spec.loader is None:
                        continue
                    mod = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(mod)
                    meta = PluginMeta(name, fpath, mod)
                    meta.hooks = getattr(mod, "HOOKS", {})
                    self._plugins[name] = meta
                except Exception as e:
                    meta = PluginMeta(name, fpath, None)
                    meta.status = "error"
                    meta.error = f"{type(e).__name__}: {e}"
                    self._plugins[name] = meta
        return list(self._plugins.keys())

    def get_plugin(self, name: str) -> Optional[PluginMeta]:
        return self._plugins.get(name)

    def call_hook(self, hook_name: str, *args, **kwargs) -> list:
        results = []
        for name, meta in self._plugins.items():
            if meta.status != "loaded":
                continue
            fn = getattr(meta.module, hook_name, None)
            if fn and callable(fn):
                try:
                    r = fn(self._ctrl, *args, **kwargs)
                    results.append({"plugin": name, "hook": hook_name, "result": r})
                except Exception as e:
                    results.append({"plugin": name, "hook": hook_name, "error": str(e)})
        return results

    def list_plugins(self) -> list:
        return [
            {"name": n, "status": m.status, "error": m.error,
             "hooks": list(m.hooks.keys()) if m.hooks else []}
            for n, m in self._plugins.items()
        ]

    def unload_all(self):
        for name in list(self._plugins.keys()):
            if name in sys.modules:
                del sys.modules[f"plugins.{name}"]
        self._plugins = {}
