# geurija

Geurija helps people follow one object through a software system. Give it the calls, database rows, and handoffs from a single trace. It draws a still for discussion and animates the same scene into a short MP4. A diamond follows the object as far as the evidence goes.

![The return slip stops at the receipt queue while delivery remains pending.](docs/library-return.png)

## Try the fictional library return

Use Python 3.12 or newer with the system dependencies for [Manim Community](https://docs.manim.community/en/stable/installation/uv.html). From a checkout of this repository, install the command in an isolated environment with uv.

```sh
uv tool install --python 3.12 .
geurija example > return.json
geurija render return.json renders/return.png
geurija render return.json renders/return.mp4 --seconds 10
```

Open the PNG or MP4 in your browser. In the example, a library kiosk accepts a book, the database closes its loan, and a job enters the receipt queue. The diamond stops at the queue. A dashed connection marks the outstanding delivery.

## Draw your own trace

Edit the example JSON. Give the scene a title, a subject identifying the object, and a context such as a run date or “Fictional example.” Each step contains:

| Field | What to put there |
| --- | --- |
| `label` | A short action the reader will recognize. |
| `operation` | The method, table field, or queue involved in that action. |
| `detail` | One short line describing what changed for this object. |
| `evidence` | A short reference such as a log entry or row ID. At a pending step, say what evidence is missing. |
| `state` | `observed` for a supported handoff, or `pending` for the unresolved end of the trace. |

A scene fits one to six steps. To zoom in, describe the inner calls of one step in a second scene and keep the subject identifiable across both. Keep labels short enough to read in a still. Geurija reads the evidence descriptions you provide. It works offline during rendering.

For a worked example of a custom Manim walkthrough, see [How to show why a database write changed the screen](src/geurija/skills/geurija/references/animating-a-write.md). It follows one saved post into two release cards and shows which database keys explain the duplicate.

## Use with a coding agent

`geurija skill-path` prints the directory of the bundled [agent skill](src/geurija/skills/geurija/SKILL.md). Give that path to your agent or link it into the agent’s skills directory. Ask it to follow one record, show the still first, and animate when requested.

The [0BSD license](LICENSE) covers this project.
