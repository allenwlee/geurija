# How to show why a database write changed the screen

Start with a question someone could answer by pausing the film. For the walkthrough that prompted this guide, it was “Did we save the post twice, or did one saved post acquire two release links?” A dot visiting each stage could illustrate either explanation. Seeing the same post ID appear in two rows with different release IDs answers the question.

## Find a visual reference on YouTube Shorts

The original walkthrough started with two videos supplied by the viewer. When you have no supplied reference, choose one yourself before drawing the storyboard.

1. **Craft the search term first.** Translate the scene into something another animator might have drawn. “One saved post points to two releases” becomes `foreign key one to many animation`. Use the name of the structure or operation and the action you want to see. Internal product names rarely help here.
2. **Search YouTube Shorts and inspect the results.** Open the most promising Shorts and play the relevant passage. In this example, look for a parent key staying visible as it appears in two child rows. If the results only discuss database design, refine the query to `foreign key copied into child rows animation` and search again.
3. **Pick one or two and stop.** One Short is enough when its motion explains the handoff. Pick a second if it contributes a different view, such as a feed item appearing after the write. In the storyboard notes, keep the query, each selected Short’s link and timestamp, and one sentence describing what stays in view and what changes. If the search yields no usable clip, record that outcome and storyboard from the trace.

## Find the frame that explains the failure

1. **Follow one observed case from its ordinary entry point.** Read the saved input, the fields the deciding function actually read, the writer, the committed rows and what the reader displayed. If a run shows where an item disappeared but gives no reason, say where the evidence ends. For a film about *why*, choose a case whose decision you can demonstrate. Distinguish what happened in the observed run from what a local replay proved.
2. **Write one causal paragraph.** Give the input, the decision, the resulting write and the reader-visible consequence. Consider a fictional release called Lantern. A reporter calls it “Lantern.” The quoted announcement calls it “Lantern Search, aka Lantern.” Extraction finds both names. The alias check reads only the reporter’s text, so both names reach the writer. It saves two releases, and the feed displays two cards.
3. **Draw the decisive still first.** Reconstruct the post with the quote nested inside it. Outline the field the check read. Underline “aka Lantern” in the other field. Keep both fields in view so the viewer can see exactly what the code missed. Use a literal excerpt and the real field names for an observed case.

## Turn the still into two views

| View | What stays on screen | What moves |
| --- | --- | --- |
| System overview · 10 seconds in the original | The feed on the right and the source object on the left | A search result becomes a stored post. Each extracted name appears beside its source. Outline the scope of the alias check. When the writer publishes, copy each surviving name into its own card. Hold the reader’s result long enough to see the duplicate. |
| Database close-up · 5 seconds in the original | One post row and the headers of the release and source-link tables | Reveal the two release IDs. Copy the same post key into both source-link rows. Pair each copy with its own release key. Hold on the resulting rows. |

The fictional example ends with these two source links.

| post_id | release_id |
| --- | --- |
| P17 | R41 |
| P17 | R42 |

Use actual keys and column names for an observed trace. If an ID is shortened, use the same distinct abbreviation everywhere. Place a name beside its owning record or label it as an annotation. If several rows commit together, show their completed state before the reader sees the change. Label compressed time when the trace spans minutes.

## What came from the video references

I sampled short passages in the actual YouTube player. In the first, an organizer gains an item. That suggested keeping the feed visible while a card appears. In the second, a lookup highlights the particular branch it follows. That suggested highlighting the field the alias check read and following specific keys into the destination rows. The repeated post ID and the two release IDs came from the trace. [ByteByteGo, around 0:44](https://www.youtube.com/watch?v=ouipSd_5ivQ&t=44s) · [ByteMonk, around 3:25](https://www.youtube.com/watch?v=Q9xD4J3tezw&t=205s)

For those longer supplied videos, I used the storyboard to locate a passage, then played it and inspected frames a moment apart. The browser player worked after a direct stream request failed. I checked that the intended video was playing and that its playback clock and decoded-frame count advanced.

## Render and check the result

The original two-view cut used two custom Python Manim scenes. Geurija’s JSON renderer produces the linear trace shown in the README. For a custom scene, Manim’s `TransformFromCopy` lets a source value stay visible while its copy travels into a new record. Keep text above the boxes that appear behind it. One draft had both names hidden during extraction, even though its final frame looked correct.

I rendered both scenes at 1280 × 720 and 30 frames per second, then used FFmpeg to produce constant-frame-rate MP4s. This command reads back one export.

```sh
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_frames,duration -of default=nw=1 overview.mp4
```

The 10-second overview had 300 frames. The 5-second close-up had 150. I inspected frames before, during and after the write, then put both MP4s in a self-contained local HTML page with a switch and native playback controls. I selected each clip in Chrome and verified that playback advanced and the expected duration loaded. Pause on the last rows at normal viewing size. Can you point to the key that repeats, the keys that differ and the effect on the screen?
