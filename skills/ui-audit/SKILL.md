---
name: ui-audit
description: Inventory every UI screen, state and asset of an existing VGAMES game, analyze gameplay-safe zones and button placement, and verify full-game UI coverage. Use before or during a full-game UI reskin, when asked for a UI inventory, coverage check, HUD or button placement, touch zones, or mentions ui-audit.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill ui-audit`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Follow [workflow.md](workflow.md) and the resources listed by preflight. A general reskin covers the whole game: inventory every screen, popup, state, component and asset from source, catalogs and runtime before concepts. A gameplay screenshot is a style sample, never the scope. Map protected view and input zones before proposing any layout change. This skill only reads, measures and proposes: it never edits game source and never approves a layout. Layout changes go to the Artist through the L gate of ../ui-reskin/workflow.md.

Never call a partial or unverified pass a complete reskin. Missing source, build or runtime evidence is UNVERIFIED, not PASS. Scripts check declared data only; they do not scan engines or open images.

Return a short result, counts of screens, states and assets, outstanding IDs, findings and remaining blockers.
