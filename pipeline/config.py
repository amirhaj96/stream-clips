"""Reads config/streamers.yaml, the one file that says who we follow."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "streamers.yaml"


@dataclass(frozen=True)
class Source:
    name: str
    platform: str
    url: str


def load_sources(path: Path = CONFIG_PATH) -> list[Source]:
    raw = yaml.safe_load(path.read_text()) or {}
    sources = []
    for i, row in enumerate(raw.get("sources", []), start=1):
        missing = [k for k in ("name", "platform", "url") if not row.get(k)]
        if missing:
            raise ValueError(f"{path.name}: source #{i} is missing {', '.join(missing)}")
        sources.append(Source(row["name"], row["platform"].lower(), row["url"].rstrip("/")))
    return sources


def find_source(name: str, platform: str) -> Source:
    for s in load_sources():
        if s.name == name and s.platform == platform:
            return s
    raise LookupError(f"No line for {name} on {platform} in config/streamers.yaml")


if __name__ == "__main__":
    by_name: dict[str, list[str]] = {}
    for s in load_sources():
        by_name.setdefault(s.name, []).append(s.platform)
    for name, platforms in by_name.items():
        print(f"{name}: {', '.join(platforms)}")
