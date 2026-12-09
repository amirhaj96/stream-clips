"""The shape every platform adapter follows.

An adapter answers two questions for one platform:
  1. list_recent: what are this channel's most recent streams?
  2. fetch_audio: give me the audio of one of them, all of it or a slice.

Later stages only talk to this interface, so adding a platform never
touches them.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class StreamItem:
    platform: str
    id: str
    url: str
    title: str
    started_at: str | None  # ISO 8601, UTC
    duration_s: float | None
    is_live: bool = False


class SourceAdapter(ABC):
    platform: str

    @abstractmethod
    def list_recent(self, channel_url: str, limit: int = 5) -> list[StreamItem]:
        """Most recent streams first."""

    @abstractmethod
    def describe(self, item_url: str) -> StreamItem:
        """Details for one stream, given its own URL."""

    @abstractmethod
    def fetch_audio(
        self,
        item: StreamItem,
        out_path: Path,
        start_s: float | None = None,
        end_s: float | None = None,
    ) -> Path:
        """Save speech-ready audio to out_path. start_s/end_s take a slice."""
