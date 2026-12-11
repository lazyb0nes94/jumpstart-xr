# Product decision log

The trail of product decisions across iterations: each first iteration of a product artifact, then each substantial decision taken in a review. The process is in [CLAUDE.md › Product decisions](../CLAUDE.md#product-decisions-traceability).

**Not here:** code, architecture and tooling decisions (those go to [ADRs](adr/)), and small layout tweaks.

## Targets

| Target | What it covers |
|---|---|
| Content spec | What is taught: procedure, mistakes, faults, scoring, quiz, real-world card ([content-spec.md](content-spec.md)) |
| Storyboard | What the trainee experiences, frame by frame ([storyboard/](storyboard/)) |
| UI/UX | Screens, HUD, menus, mockups, input and interaction, journeys, the instructor console ([ux-flows.md](ux-flows.md)) |
| Scope | What is in v1, v1.1 or out; feature priorities ([brd.md](brd.md)) |
| Art & audio | Visual style, models, voice-over, sound, subtitles |
| Analytics | What is measured and shown in the debrief and admin dashboard (not how it is stored) |

A decision that touches several targets lists them all, main one first: `Storyboard, UI/UX`.

## Rules for entries

- One row per decision. IDs are `PD-001`, `PD-002`, … and are never reused or renumbered.
- Description: what was decided and, if not obvious, why. At most 3 sentences and 250 characters; shorter is better.
- A first iteration has a title starting with `First iteration:`.
- A decision that reverses an earlier one says so: `Replaces PD-007.` The old row stays.

## Log

| ID | Date | Target | Title | Description |
|---|---|---|---|---|
| PD-001 | 2026-12-04 | Scope | First iteration: BRD goal and overview | v1 targets VR and the web client with basic multiplayer. Fault injection moves to v1.1, and a trainer dashboard is added as a third user. |
| PD-002 | 2026-12-05 | Content spec | First iteration: content spec v0.3 | Baseline after the source cross-check: procedure S01–S16, mistakes M01–M13, faults, scoring, quiz and real-world card. Owner decisions D1–D17 stay in content-spec §9. |
| PD-003 | 2026-12-08 | Storyboard | First iteration: trainee storyboard v0.1 | All trainee frames drafted, one row per phase, from the start screen to the real-world card. No images yet; each frame shows its planned shot. |
| PD-004 | 2026-12-11 | Storyboard | Mode-neutral frame images | The image and minimap show the same moment in every mode; Learn/Practice/Check differences are written in the mode boxes only. |
