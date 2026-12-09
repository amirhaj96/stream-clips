"""Can this machine get a streamer's audio from one platform?

Three rungs, stopping at the first that fails:
  list    see the latest finished stream
  sample  pull the first 10 minutes of audio
  full    pull the whole stream's audio and time it

Audio is written to a scratch folder and deleted when the run ends.
Only titles, sizes and timings are printed or saved.

    python -m pipeline.source_test --platform twitch
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from .audio import duration_s
from .config import find_source
from .sources import get_adapter

RUNGS = ("list", "sample", "full")


def _hms(seconds: float | None) -> str:
    if seconds is None:
        return "?"
    s = int(round(seconds))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def run(platform: str, name: str, item_url: str | None, rungs: list[str], sample_s: int) -> dict:
    result: dict = {
        "platform": platform,
        "streamer": name,
        "machine": "github" if os.environ.get("GITHUB_ACTIONS") else "local",
        "when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "rungs": {r: {"status": "skipped"} for r in RUNGS},
    }
    adapter = get_adapter(platform)
    item = None

    def attempt(rung: str, fn) -> bool:
        if rung not in rungs:
            return True
        t0 = time.monotonic()
        try:
            details = fn()
            result["rungs"][rung] = {"status": "ok", "took_s": round(time.monotonic() - t0, 1), **details}
            return True
        except Exception as e:  # report every failure the same way
            result["rungs"][rung] = {
                "status": "failed",
                "took_s": round(time.monotonic() - t0, 1),
                "error": f"{type(e).__name__}: {e}"[:600],
            }
            return False

    def do_list() -> dict:
        nonlocal item
        if item_url:
            items = [adapter.describe(item_url)]
        else:
            items = adapter.list_recent(find_source(name, platform).url, limit=3)
        if not items:
            raise RuntimeError("The channel page listed no streams.")
        finished = [i for i in items if not i.is_live and i.duration_s]
        if not finished:
            raise RuntimeError("Streams were listed, but none is finished yet.")
        item = finished[0]
        return {
            "seen": len(items),
            "title": item.title,
            "url": item.url,
            "started_at": item.started_at,
            "length": _hms(item.duration_s),
        }

    with tempfile.TemporaryDirectory(prefix="source-test-") as tmp:
        tmp_path = Path(tmp)

        def do_sample() -> dict:
            out = adapter.fetch_audio(item, tmp_path / "sample.ogg", 0, sample_s)
            got = duration_s(out)
            if abs(got - min(sample_s, item.duration_s)) > 20:
                raise RuntimeError(f"Asked for {sample_s}s of audio, got {got:.0f}s.")
            return {"audio_length": _hms(got), "size_mb": round(out.stat().st_size / 1e6, 2)}

        def do_full() -> dict:
            t0 = time.monotonic()
            out = adapter.fetch_audio(item, tmp_path / "full.ogg")
            took = time.monotonic() - t0
            got = duration_s(out)
            if abs(got - item.duration_s) > max(60, item.duration_s * 0.02):
                raise RuntimeError(f"Stream is {_hms(item.duration_s)} long, audio is {_hms(got)}.")
            return {
                "audio_length": _hms(got),
                "size_mb": round(out.stat().st_size / 1e6, 1),
                "speed": f"{got / took:.0f}x real time",
            }

        if attempt("list", do_list) and item is not None:
            if attempt("sample", do_sample):
                attempt("full", do_full)

    result["passed"] = all(result["rungs"][r]["status"] == "ok" for r in rungs)
    return result


def as_markdown(result: dict) -> str:
    lines = [
        f"## Source test: {result['platform']} from {result['machine']}",
        "",
        "| Rung | Result | Took | Details |",
        "|---|---|---|---|",
    ]
    for rung in RUNGS:
        r = result["rungs"][rung]
        took = f"{r['took_s']}s" if "took_s" in r else ""
        details = r.get("error") or ", ".join(
            f"{k}: {v}" for k, v in r.items() if k not in ("status", "took_s", "url")
        )
        lines.append(f"| {rung} | {r['status']} | {took} | {details.replace('|', '/')} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--platform", required=True)
    p.add_argument("--name", default="threadguy")
    p.add_argument("--item-url", default=None, help="test one specific stream instead of the latest")
    p.add_argument("--rungs", default=",".join(RUNGS))
    p.add_argument("--sample-seconds", type=int, default=600)
    p.add_argument("--out", default=None, help="where to save the result as JSON")
    args = p.parse_args()

    rungs = [r.strip() for r in args.rungs.split(",") if r.strip()]
    unknown = [r for r in rungs if r not in RUNGS]
    if unknown:
        p.error(f"unknown rung(s): {', '.join(unknown)}")

    result = run(args.platform, args.name, args.item_url or None, rungs, args.sample_seconds)
    report = as_markdown(result)
    print(report)

    out = Path(args.out) if args.out else Path("data/source_test") / f"{args.platform}-{result['machine']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2))

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write(report)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
