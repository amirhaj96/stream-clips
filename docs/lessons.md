# Lessons

Takeaways for the AI-engineering learning path, organised by topic. Each one is a rule of thumb you can reuse on another project.

## Plain code or AI judgement?

- **Ask "is there one right answer?"** If yes (download this file, cut at 01:02:03), write plain code. If the answer depends on taste or meaning (is this take interesting?), that is where a model earns its cost.
- **Keep the AI part small and late.** Everything before it (fetch, transcribe) should be boring and repeatable, so when the output looks wrong you know the judgement step is the only suspect.

## Architecture

- **Stages that hand over files.** If each stage writes a file the next one reads, you can re-run, swap or inspect any stage alone. This is the same idea as nodes passing state in LangGraph, without the framework.
- **Adapters hide differences.** Twitch, YouTube and a podcast feed look different, but the pipeline only needs "list recent" and "fetch audio". Put the differences behind one small interface and the rest of the system never changes.
- **Config over code.** If adding a streamer means editing code, the design is wrong. One line in a config file is the test.

## Orchestration

- **A framework is a cost until a step needs it.** Agents and LangGraph pay off when a step has to decide what to do next, loop, or recover using judgement. A fixed sequence does not need them.

## Testing

- **Prove the riskiest thing first.** The whole project depends on a cloud machine reaching the stream. Test that before building anything that relies on it.
- **Use a control.** Run the same test on a machine you know works (the Mac). If it passes there and fails in the cloud, the cause is the network, not the code.
- **Climb in rungs.** List, then a 10-minute sample, then the full file. The first rung that fails tells you where the problem is.

- **Measure, do not assume.** A 10-minute sample from YouTube took five minutes, while the full 82-minute file took 45 seconds. Asking for a slice forces a slow path. On YouTube it is quicker to take the whole file and cut it afterwards.
- **Read the real cause, not the first error.** "ffmpeg is not installed" appeared when ffmpeg was installed. The download tool was looking for it under a different name. An error tells you where it stopped, not always why.

## Working in public

- **A public repo publishes more than code.** Logs, docs, commit names and email addresses are all visible. Decide what stays out before the first push, not after.
