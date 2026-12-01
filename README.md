# geurija

### Geurija (그리자) means "Let's Draw!" in Korean.

Reading agent output all day can be tiring. Agents often use shorthand, jargon-laced prose that can be extremely dense and difficult to understand, while a human has at his/her disposal a whiteboard to better illustrate especially complex ideas. This project gives your agent something better: a way not just to visually represent an idea but animate it.

In particular, [3Blue1Brown] (https://www.youtube.com/c/3blue1brown)'s videos are immensely helpful. So  geurija turns an evidence-backed software trace into a still or a short using his [Manim](https://github.com/ManimCommunity/manim), an open-source Python library for creating animations from code. Follow a record through a database write, or show how a decision changes which records reach the next step. Use the built-in renderer for a structured trace and the custom Manim workflow for scenes that need to follow several records through a branch or retry.

## See what survives a delayed ranking

In this fictional Chatter example, the 09:30 ranking is held and its saved capture stays available. At 10:00, the outage comes from recent captures, while the benchmark correction comes from an earlier pending decision. The custom Manim scene follows both stories into the final ranking.

![Animated Chatter recovery scene. A delayed ranking moves aside while its saved capture remains. An outage from recent captures and an older pending correction advance as the two 10:00 leads.](docs/chatter-recovery.gif)

[Watch the 14-second Manim clip](docs/chatter-recovery.mp4) · [View the final frame](docs/chatter-recovery.png)

Start with a question the viewer should be able to answer. Draw the opening still, show what changes and what survives, then pause before the result so the viewer can predict it. The guide covers storyboarding, Manim techniques, and the prediction test. [Decision and recovery workflow](src/geurija/skills/geurija/references/animating-a-decision.md)

## Render a structured trace

Use Python 3.12 or newer with the [Manim system dependencies](https://docs.manim.community/en/stable/installation/uv.html). Narrated MP4s also need FFmpeg and an installed system voice (macOS `say` or eSpeak NG). From a checkout:

```sh
uv tool install --python 3.12 .
geurija example lantern > scene.json
geurija render scene.json write.mp4
geurija render scene.json narrated.mp4 --detail 1
geurija render scene.json neighbors.mp4 --zoom 1
geurija render scene.json inside.mp4 --detail 1 --zoom -1
```

The fictional Lantern example follows post P17. Two names reach the writer. The original keys stay visible while copies of P17, R41, and R42 travel into two rows of `release_sources`. Pause the last frame and read each pair across.

![One source key, P17, paired with R41 and R42 in two release source rows.](docs/lantern-write.png)

| Option | What the viewer gets |
| --- | --- |
| `--detail 0` (default) | Five silent seconds showing the change. |
| `--detail 1` | Thirty seconds with three spoken beats explaining input, change and evidence. |
| `--zoom -1` | Inside the method, with its recorded internal steps. |
| `--zoom 0` (default) | The focal method. |
| `--zoom 1` | The previous, focal and next steps, as available in the trace. |
| `--zoom 2` | The enclosing unit and its traced members, including the focal method. |

Positive zoom steps back for context. Negative zoom moves inside. Either detail level works with each zoom. A PNG shows the final frame at the selected scope. For the original whole-trace overview with a custom duration ([library return still](docs/library-return.png)), use `geurija render scene.json overview.mp4 --seconds 10`.

## Find a visual reference

For fresh YouTube Shorts research, your **agent needs Exa or an equivalent search provider such as Firecrawl**. Configure the provider in your agent. Geurija's renderer reads local files and works offline. An existing reference or previously documented motion can be used immediately, including the two checked Shorts in the worked example.

Search by what needs to move. Try the database operation, a description of the visible action, and a familiar example. Open the shortlisted videos in a player, select one or two, and record the link, timestamp and transferable move. Search results and transcripts help with discovery. Frame inspection tells you whether the motion works. The same reference serves different detail levels and zooms. [Worked search and selection](src/geurija/skills/geurija/references/animating-a-write.md#find-a-visual-reference-on-youtube-shorts)

## Describe your trace

Use `geurija example` for a library return or `geurija example lantern` for a database write. Set `context` to the run date or the example's fictional status. Keep the same `subject` across views.

| Scene field | Meaning |
| --- | --- |
| `steps` | One to six ordered steps. Each has a short `label`, `operation`, `detail` describing the effect, an `evidence` reference, and `state` (`observed` or a final `pending`). |
| `focus` | Zero-based index of the method being explained. Defaults to the first step. |
| `inside` | The focal method's traced internal steps, in the same format. Required for zoom −1. |
| `parent` | A `label` and ordered `members` (step indices) for the enclosing unit. Required for zoom +2. |
| `narration` | Three spoken lines for each narrated zoom, keyed by `"-1"`, `"0"`, `"1"`, or `"2"`. The renderer times the three beats to the actual speech. |
| `write` | For a committed relationship write, name the `source` table, its `key`, the `target` table and its `keys`, and the link `table` and two `columns`. Optional `labels` identify the findings for the target keys. Optional `cause` explains why they reached the writer. |

The bundled agent skill describes how to trace an ordinary call, storyboard a write or a recovery, and verify the finished film. Run `geurija skill-path` to locate it. [Agent instructions](src/geurija/skills/geurija/SKILL.md)

## License

Geurija uses the Zero-Clause BSD license (0BSD). You can use, copy, modify, and distribute it for any purpose, including commercially, without an attribution requirement. [License text](LICENSE)
