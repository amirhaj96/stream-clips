# Status

Last updated: 9 Dec 2026

## Where we are

- **Step 1, scaffold:** done. Repo, docs and config exist. threadguy is configured on Twitch and YouTube.
- **Step 2, source test:** half done. The test passes on the Mac for Twitch and YouTube. The GitHub runs, which are the real question, have not happened yet (see "Waiting on the owner").

## What works

- `python -m pipeline.config` reads the config and prints the sources.
- `python -m pipeline.source_test --platform twitch` (or `youtube`) lists the latest finished stream, pulls a 10-minute sample, then pulls the full audio, and reports sizes and timings.
- Adapters exist for: `twitch`, `youtube`.
- Audio comes out as mono 16 kHz Opus at 24 kbps: about 9 MB per hour of stream.

## Source test results

Can each machine get the audio? Three rungs: list the latest stream, pull a 10-minute sample, pull the full stream. Test stream: "LIVE: REACTING TO FOMC", 9 Dec 2026, 1h22m.

| Platform | Machine | List | Sample | Full | Notes |
|---|---|---|---|---|---|
| Twitch | Mac | ok | ok, 7s | ok, 56s, 12.7 MB | Twitch offers an audio-only version, so no video is downloaded |
| Twitch | GitHub | not run | not run | not run | Blocked on the login step below |
| YouTube | Mac | ok | ok, 308s | ok, 45s, 13.4 MB | The sample is slower than the full file. See lessons |
| YouTube | GitHub | not run | not run | not run | Expected to be blocked as a bot |
| Kick | GitHub | not run | not run | not run | threadguy has a Kick channel with no past streams. Will test reachability with another public channel |
| X | GitHub | not run | not run | not run | Needs the address of one of his X broadcasts |

## Known gaps

- The GitHub Actions file (`.github/workflows/source-test.yml`) is written but only exists on the Mac. GitHub refused the upload because the login lacks the `workflow` permission.
- YouTube's "started at" time is when the video was published, not when the stream began. Twitch gives the true start. Matters later for timestamped links.

## Waiting on the owner

1. Run `gh auth refresh -h github.com -s workflow` in a terminal and approve it in the browser. Then tell Claude to continue.
2. Before step 3: create a free Groq key at https://console.groq.com/keys and add it at https://github.com/amirhaj96/stream-clips/settings/secrets/actions/new with the name `GROQ_API_KEY`.

## Next

1. Push the Actions file and run the Twitch test on GitHub. This is the result the whole project depends on.
2. Run YouTube, then Kick, then X on GitHub, one at a time, and fill in the table.
3. If Twitch works from GitHub: step 3, transcribe one full Twitch stream end to end. If not: stop and review the free alternatives.
