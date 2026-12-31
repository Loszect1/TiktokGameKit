---
name: vfx
description: Design, review or implement game VFX and juice (hit, reward, ambient effects, haptics) with readability, safety and mobile budgets, from approved art direction and real runtime evidence.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill vfx`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Follow [workflow.md](workflow.md) and the resources listed by preflight. Classify the game by observed mechanics, build an event hierarchy and VFX Style DNA from the approved art direction, and wait for Artist approval before implementing. Preserve gameplay logic, hitboxes, save data and ad flows. Effects are an optional layer: the game must play identically with them reduced or off. Budgets come from the project's runtime budget; never invent device limits. Motion cannot be judged from a still image: evidence is frame sequences or video from the running build on the target device, plus measurements. Missing runtime is BLOCKED or NOT_RUN, never PASS.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
