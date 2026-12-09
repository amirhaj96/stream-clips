"""YouTube full streams (the channel's "Live" tab)."""
from __future__ import annotations

from pathlib import Path

from . import _ytdlp, register
from .base import SourceAdapter, StreamItem


@register
class YouTubeAdapter(SourceAdapter):
    platform = "youtube"

    # A modest audio-only stream is plenty for speech. Fall back to whatever exists.
    AUDIO_FORMAT = "bestaudio[abr<=70]/worstaudio/bestaudio/worst"

    def list_recent(self, channel_url: str, limit: int = 5) -> list[StreamItem]:
        listing = f"{channel_url.rstrip('/')}/streams"
        return [self.describe(u) for u in _ytdlp.list_urls(listing, limit)]

    def describe(self, item_url: str) -> StreamItem:
        return _ytdlp.describe(self.platform, item_url)

    def fetch_audio(
        self,
        item: StreamItem,
        out_path: Path,
        start_s: float | None = None,
        end_s: float | None = None,
    ) -> Path:
        return _ytdlp.fetch_audio(item, out_path, self.AUDIO_FORMAT, start_s, end_s)
