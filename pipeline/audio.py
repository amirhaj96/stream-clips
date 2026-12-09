"""Small ffmpeg helpers shared by every stage that touches audio."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path


def ffmpeg_path() -> str:
    """ffmpeg from the system if present (GitHub), else the copy in .venv (Mac)."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
    except ImportError as e:
        raise RuntimeError("ffmpeg not found. Install it, or pip install imageio-ffmpeg.") from e
    # The bundled copy has a long versioned filename. yt-dlp only recognises a
    # file called exactly "ffmpeg", so give it a shortcut with that name.
    real = Path(imageio_ffmpeg.get_ffmpeg_exe())
    link = Path(__file__).resolve().parent.parent / "data" / "bin" / "ffmpeg"
    if not link.exists() or link.resolve() != real.resolve():
        link.parent.mkdir(parents=True, exist_ok=True)
        link.unlink(missing_ok=True)
        link.symlink_to(real)
    # Put the shortcut's folder on the search path so every tool finds it.
    os.environ["PATH"] = f"{link.parent}{os.pathsep}{os.environ.get('PATH', '')}"
    return str(link)


def to_speech_audio(src: Path, dst: Path) -> Path:
    """Convert anything to small speech-ready audio: mono, 16 kHz, Opus at 24 kbps.

    Speech-to-text models work at 16 kHz mono, so nothing useful is lost,
    and three hours comes out at about 32 MB instead of several hundred.
    """
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_path(), "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(src), "-vn", "-ac", "1", "-ar", "16000",
        "-c:a", "libopus", "-b:a", "24k", str(dst),
    ]
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"ffmpeg could not convert the audio: {done.stderr.strip()[-400:]}")
    return dst


def duration_s(path: Path) -> float:
    """Length of a media file in seconds."""
    done = subprocess.run([ffmpeg_path(), "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", done.stderr)
    if not m:
        raise RuntimeError(f"Could not read the length of {path.name}")
    h, mnt, s = m.groups()
    return int(h) * 3600 + int(mnt) * 60 + float(s)
