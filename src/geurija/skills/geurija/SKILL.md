---
name: geurija
description: Turn a software trace into a still flowchart or a short animation following one object through methods, database records, and handoffs. Use when a user wants to see how a particular example moves through a system.
---

Pick the object the viewer should recognize in every step. Begin with the ordinary caller. Check the implementation for possible transitions and the run evidence for what happened to this particular object. A fixture, replay, or hypothetical sequence belongs in a scene labeled accordingly.

Run `geurija example` for the scene format. Record the caller or storage operation, its concrete effect, and a short evidence reference at each step. Put the run date or the example's fictional status in `context`. End an observed trace at the first unsupported handoff with `state: pending`. Distinguish a queued request from its execution, and a returned object from its committed database row.

Render a still with `geurija render scene.json scene.png`. Read the actual image at viewing size. For a requested animation, render the same scene with `geurija render scene.json scene.mp4 --seconds 10`, adjusting the duration to the request. A deeper view can use a second scene that expands a single step while preserving the object and its boundary evidence. Keep scene files and exports with the project that owns the evidence.
