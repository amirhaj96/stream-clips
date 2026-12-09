"""Shared yt-dlp plumbing. Several platforms can be reached through yt-dlp,
so the adapters stay thin and only say what is different about their platform."""
from __future__ import annotations

import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yt_dlp
from yt_dlp.utils import DownloadError, download_range_func

from ..audio import ffmpeg_path, to_speech_audio
from .base import StreamItem


class SourceError(RuntimeError):
    """The platform refused, or the stream could not be found or fetched."""


def _opts(**extra) -> dict:
    base = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "retries": 5,
        "fragment_retries": 10,
        "ffmpeg_location": ffmpeg_path(),
    }
    base.update(extra)
    return base


def _clean(err: Exception) -> str:
    text = re.sub(r"\x1b\[[0-9;]*m", "", str(err))
    text = text.split("; please report this issue")[0]
    return text.replace("ERROR: ", "").strip()


def list_urls(listing_url: str, limit: int) -> list[str]:
    """The newest item URLs from a channel page, without fetching details."""
    try:
        with yt_dlp.YoutubeDL(_opts(extract_flat="in_playlist", playlistend=limit)) as ydl:
            info = ydl.extract_info(listing_url, download=False)
    except DownloadError as e:
        raise SourceError(_clean(e)) from e
    return [e["url"] for e in (info.get("entries") or []) if e and e.get("url")]


def describe(platform: str, item_url: str) -> StreamItem:
    try:
        with yt_dlp.YoutubeDL(_opts()) as ydl:
            info = ydl.extract_info(item_url, download=False)
    except DownloadError as e:
        raise SourceError(_clean(e)) from e
    ts = info.get("timestamp") or info.get("release_timestamp")
    return StreamItem(
        platform=platform,
        id=str(info["id"]),
        url=info.get("webpage_url") or item_url,
        title=info.get("title") or "",
        started_at=datetime.fromtimestamp(ts, timezone.utc).isoformat() if ts else None,
        duration_s=float(info["duration"]) if info.get("duration") else None,
        is_live=bool(info.get("is_live")) or info.get("live_status") in ("is_live", "post_live"),
    )


def fetch_audio(
    item: StreamItem,
    out_path: Path,
    audio_format: str,
    start_s: float | None = None,
    end_s: float | None = None,
) -> Path:
    """Download with yt-dlp into a scratch folder, then convert to speech-ready audio."""
    with tempfile.TemporaryDirectory(prefix="fetch-") as tmp:
        extra: dict = {
            "format": audio_format,
            "outtmpl": str(Path(tmp) / "raw.%(ext)s"),
            "concurrent_fragment_downloads": 8,
        }
        if start_s is not None or end_s is not None:
            extra["download_ranges"] = download_range_func(None, [(start_s or 0, end_s or float("inf"))])
        try:
            with yt_dlp.YoutubeDL(_opts(**extra)) as ydl:
                ydl.extract_info(item.url, download=True)
        except DownloadError as e:
            raise SourceError(_clean(e)) from e
        raw = [p for p in Path(tmp).iterdir() if p.is_file() and not p.name.endswith(".part")]
        if not raw:
            raise SourceError("The download finished but produced no file.")
        return to_speech_audio(max(raw, key=lambda p: p.stat().st_size), out_path)
