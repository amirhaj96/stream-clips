"""Platform adapters. Register each new one here, and nowhere else."""
from __future__ import annotations

from .base import SourceAdapter, StreamItem

ADAPTERS: dict[str, type[SourceAdapter]] = {}


def register(cls: type[SourceAdapter]) -> type[SourceAdapter]:
    ADAPTERS[cls.platform] = cls
    return cls


def get_adapter(platform: str) -> SourceAdapter:
    _load_all()
    if platform not in ADAPTERS:
        known = ", ".join(sorted(ADAPTERS)) or "none yet"
        raise LookupError(f"No adapter for '{platform}'. Available: {known}")
    return ADAPTERS[platform]()


def _load_all() -> None:
    # Importing a module runs its @register line.
    import importlib
    import pkgutil

    for mod in pkgutil.iter_modules(__path__):
        if not mod.name.startswith("_") and mod.name != "base":
            importlib.import_module(f"{__name__}.{mod.name}")


__all__ = ["SourceAdapter", "StreamItem", "get_adapter", "register"]
