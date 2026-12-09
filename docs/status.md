# Status

Last updated: 9 Dec 2026

## Where we are

- **Step 1, scaffold:** done. Repo, docs and config exist. threadguy is configured on Twitch and YouTube.
- **Step 2, source test:** in progress.

## What works

- `python -m pipeline.config` reads the config and prints the sources.

## Source test results

Can each machine get the audio? Three rungs: list the latest stream, pull a 10-minute sample, pull the full stream.

| Platform | Machine | List | Sample | Full | Notes |
|---|---|---|---|---|---|
| Twitch | Mac | not run | not run | not run | |
| Twitch | GitHub | not run | not run | not run | |
| YouTube | Mac | not run | not run | not run | |
| YouTube | GitHub | not run | not run | not run | |
| Kick | GitHub | not run | not run | not run | |
| X | GitHub | not run | not run | not run | |

## Waiting on the owner

- Add the `workflow` permission to the GitHub login (needed to upload the GitHub Actions file).
- Create a free Groq key and add it as the repo secret `GROQ_API_KEY` (needed from step 3).

## Next

- Finish step 2, then step 3: transcribe one full Twitch stream end to end.
