# Decisions

A short log of each architectural decision and why. Newest at the bottom.

## 1. GitHub Actions on a public repo is the runner (9 Dec 2026)

**Why:** standard runners are free and unlimited on public repos, and a job can run for up to 6 hours. That covers after-the-stream processing and, later, recording live. Nothing depends on the Mac.
**Trade-off:** code, docs and run logs are public. So audio, transcripts, clips and secrets never go in the repo or the logs, and personal details stay out of committed files.

## 2. Python for every stage (9 Dec 2026)

**Why:** yt-dlp, streamlink, the Groq client and LangGraph are all Python. One language means one setup on the Mac and on GitHub.
**Trade-off:** none that matters at this size.

## 3. Stages talk through files, not through each other (9 Dec 2026)

**Why:** each stage reads a file and writes a file. Any stage can be re-run alone, swapped, or inspected by opening its output. A failure in clipping never forces a re-download.
**Trade-off:** more files on disk and a little more bookkeeping than one long script.

## 4. One adapter per platform behind one interface (9 Dec 2026)

**Why:** every platform answers the same two questions (`list_recent`, `fetch_audio`). Later stages never know which platform the audio came from, so adding Kick or a podcast feed is one new file plus one config line.
**Trade-off:** the interface has to stay small. Anything only one platform can do stays inside that platform's adapter.

## 5. No AI, agents or LangGraph in the mechanical stages (9 Dec 2026)

**Why:** listing, downloading, chunking and cutting have one right answer. Plain code is free, fast, and gives the same result every time. An LLM there would add cost and a new way to fail.
**Trade-off:** none. AI comes in at "find takes", where judgement is the whole job.

## 6. yt-dlp is left unpinned (9 Dec 2026)

**Why:** platforms change their sites often, and yt-dlp ships fixes within days. A pinned old version is the most likely cause of a sudden failure.
**Trade-off:** a new release could in theory break something. The source test will show it straight away.

## 7. The source test reuses the real adapter and uploads nothing (9 Dec 2026)

**Why:** what passes the test is exactly what the pipeline will run. Audio is deleted when the run ends, so the public logs only show titles, sizes and timings.
**Trade-off:** slightly more setup than a throwaway script. Results are copied into `docs/status.md` by hand (by Claude) instead of the job editing the repo, which avoids two writers overwriting each other.
