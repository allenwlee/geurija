# Animate a decision or recovery in Manim

Use this workflow when explaining how a branch, retry, rolling window, or earlier decision affects the current result. Start with an actual question such as “If an earlier ranking never finished, what can the next run still use?” The film should give the viewer enough information to make a prediction.

## Establish what each object can do

1. Read the normal entry point, the condition that controls the decision, and the code that produces the result. Identify each input by its record or other stable identity. For each record, write down where it came from, what changes, and where it can go next.
2. Choose one case with a determinate result. Label it as observed, replayed, or fictional. For a replay or fictional case, stipulate external inputs that affect the outcome, such as a classifier response or worker claim. Confirm the expected result from the code or an existing test.
3. Choose one condition to change for the comprehension check. Write the expected outcome for that variant before storyboarding.

## Compose the still and storyboard the handoff

| Beat | What the viewer should see |
| --- | --- |
| Opening still | Show the object types and where each relevant input lives. Introduce the question before the action starts. Check the still at the actual viewing size. |
| Decision | Bring the condition into view. Follow the object affected by the decision and keep any surviving record visible. Pause before revealing the result. |
| Result | Trace each output back to its source. Hold the last frame long enough to inspect the result and its origins. |

Keep the same label and visual identity for the same object across panels. Use a camera move when the viewer needs to see a detail and then regain context. Use a persistent object for a state change, a copy when the source remains available, and a distinct object when something new is created. If familiar motion would clarify the action, [reuse or find a short reference](animating-a-write.md#find-a-visual-reference-on-youtube-shorts) for the specific movement.

Use the standard Geurija scene when the sequence fits a linear trace or the supported link write. For a custom Manim scene, group each record's label and shape with `VGroup`. `MovingCameraScene` can zoom in on the deciding condition and restore the overview. `TransformFromCopy` can show a saved record contributing evidence while its original remains visible. Render the opening still before tuning the timing. Inspect the exported video just before the decision, immediately after it, and at the end.

## Test what the viewer can predict

1. Show the opening still briefly. Ask what problem the system is about to solve and which two things they would follow. Record the first answer.
2. Play through the decision and pause before the outcome. Ask what survives, what reaches the next step, and where each result comes from. Then show the outcome so they can check their prediction.
3. Change one input or condition. Ask what now proceeds, what waits, and why. Use the answer key written before editing. Judge comprehension before asking about visual preference.

When comparing versions, use the same facts, reveal order, and viewing time. Let each design choose its own composition and motion. Hide the renderer names until after scoring, and give each new viewer one randomly assigned version when possible. With one viewer, use matched cases and record the order. Familiarity with the first version can help on the second. Treat a small trial as feedback on the explanations.

## Worked example with a delayed ranking

In this fictional case, a **benchmark correction** qualified earlier and stayed pending. An **outage** appeared in a later saved capture. The ranking for that capture never finished. When the next run starts, the older job has reached its recovery deadline and has neither a live worker claim nor a completed response. The next run's stipulated ranking qualifies the outage.

- **Opening.** Put the capture timeline above the ranking jobs. At the delayed timestamp, give the saved outage observation and the queued job separate objects. Place the older correction in a pending tray.
- **Decision.** Show why the older job is eligible to be set aside. Move its job card. Keep the saved outage observation at the same timestamp. Show the next run's selection window around the eligible captures.
- **Result.** Trace the outage from the recent captures and the correction from the older pending tray into the two lead positions.
- **Changed condition.** Give the older worker a live claim when the next run tries to start. Ask what can happen now. In this scenario, capture can still save evidence and the next ranking waits.
