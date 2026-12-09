# stream-clips

A free, repeatable pipeline that takes a list of streamers and podcasts and, for each new stream, produces a timestamped transcript, a summary, the meaningful takes, and captioned clips queued for manual approval.

Read `docs/status.md` first in every new session. It says what works and what is next.

## Working rules

- The owner directs and does not write or read code. Explain in plain English. If something is wrong, they say what they want and you fix it.
- One step at a time. Each step ends with something that can be tested and seen working before the next begins.
- At each decision, briefly explain the choice and the trade-off, with a practical tip: which parts are plain code, which need AI judgement, and why.
- Commit and push on your own, like auto-save. Do not ask each time. Commits go straight to `main`.
- **Never post, send or publish anything** (X, email, messages) without the owner's explicit OK. Posting is manual.
- **Everything must be free.** No paid APIs, no paid proxies, no paid scraping services. If a step can only work by paying, stop and say so.
- **Nothing may depend on the owner's Mac being on.** The Mac is only for building and testing. Production runs on GitHub Actions.
- **This repo is public.** Code and docs only. Audio, transcripts, clips and secrets never go in the repo or in run logs. Secrets live only in GitHub Secrets. Keep personal details out of every committed file.

## Architecture

Separate stages. Each one writes a file that the next one reads, so any stage can be re-run or swapped alone:

```
detect → fetch audio → transcribe → find takes → summarise → clip → review queue
```

- **Plain code first.** Detecting, downloading, chunking, transcribing and cutting are fixed steps: plain scripts. Only "what is meaningful", the summary and the clip boundaries need an LLM.
- **No agents or LangGraph until a step needs them.** When one does, record in `docs/decisions.md` why it earns its place.
- **One source adapter per platform** in `pipeline/sources/`, all with the interface in `pipeline/sources/base.py` (`list_recent`, `fetch_audio`). Adding a platform must not touch the other stages.
- **State:** track which streams are done so nothing is processed twice. Retries must not create duplicates.
- **Evals from the start:** a small set of real transcripts with the takes the owner marked as meaningful, plus an accuracy check on names and tickers.
- **Skills:** turn a capability (transcribe, find takes, clip) into a Claude Code skill once it works, not before.

Working files go in `data/` (ignored by Git).

## How to add a streamer

Add one line to `config/streamers.yaml`:

```yaml
  - {name: somebody, platform: twitch, url: "https://www.twitch.tv/somebody"}
```

Nothing else changes. A streamer on two platforms gets two lines with the same name.

## Commands

```bash
.venv/bin/python -m pipeline.config          # print the configured sources
.venv/bin/python -m pytest -q                # run the checks
.venv/bin/python -m pipeline.source_test --platform twitch   # can we get audio?
```

Setup on a new machine: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt`

## Project memory

- `docs/status.md`: what works, what is tested, what is next. Update at the end of every session.
- `docs/decisions.md`: each architectural decision and why.
- `docs/lessons.md`: takeaways for the owner's AI-engineering learning path, organised by topic, not by date.
- `CLAUDE.local.md` (not in Git): personal context that must stay off the public repo.
