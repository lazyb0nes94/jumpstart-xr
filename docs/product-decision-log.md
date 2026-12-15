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
| PD-005 | 2026-12-11 | Storyboard, Analytics | Analytics in every frame | Each frame gets an Analytics box with the events its step records. Events every step shares (start, finish, time, mode, platform, mistakes) are defined once on the board. The box adds mode or platform lines only where they differ. |
| PD-006 | 2026-12-11 | Storyboard, UI/UX | Learn idle nudge | Learn only: after 30 s with no action, rings shrink onto the current object, or toward where to act next if there is none. If the object is off screen, its navigation arrow also pulses. No nudge in Practice or Check. |
| PD-007 | 2026-12-11 | UI/UX, Storyboard | Haptics rules | VR haptics follow one board rule set: short one-shot pulses on the acting hand, always paired with a sound or visual, stronger only for rare or critical events. Haptics on/off and intensity in settings. No web haptics. |
| PD-008 | 2026-12-11 | Art & audio, Storyboard | Asset list with typed IDs | A new asset list holds every asset the storyboard mentions, grouped by type, with the type in a three-digit ID (AST3D-001, ASTSFX-001). The storyboard always gives ID + name. Reuse assets wherever reasonable. |
| PD-009 | 2026-12-11 | UI/UX, Scope | Standing VR, subtitles always on | VR is a standing experience; the brief's seated mode is dropped. Subtitles are always shown, with no off switch. No colour-blind mode; polarity keeps + / − symbols as well as colour. |
| PD-010 | 2026-12-11 | UI/UX, Storyboard | Navigation arrow | Learn only: while the next object of interest is off screen, a screen-space arrow at the edge points to it. It pulses when the idle nudge (PD-006) fires. A shared-mechanics frame will show it. |
| PD-011 | 2026-12-14 | Storyboard, UI/UX, Analytics | Tutorial replaces shared mechanics | The shared-mechanics row becomes a Tutorial: sequential frames in Learn style, solo only, offered at every app launch, skippable, and started any time from a Play tutorial menu button. It records no analytics. |
| PD-012 | 2026-12-14 | Storyboard | Minimaps show only what is there | Menu and pre-scenario frames show no gear; tutorial frames show only the objects that frame uses. |
| PD-013 | 2026-12-14 | UI/UX, Scope | Web client moves between standpoints only | No free movement (WASD, joystick) on the web client, to keep the controls simple for non-gamers. |
| PD-014 | 2026-12-14 | UI/UX, Storyboard | Inspect with a radial fill | Looking at an object up close for 1.5 s inspects it. A radial icon fills while it counts, so the trainee sees it working (VR gaze and the web close-up alike). |
| PD-015 | 2026-12-14 | UI/UX, Scope | Requests by buttons, voice chat with a human | The trainee asks through request buttons next to the partner. The scripted partner answers by voice, then acts; a human partner answers over voice chat, so voice chat is in v1. |
| PD-016 | 2026-12-14 | UI/UX, Storyboard | A hint shows the Learn outline | In Practice, every hint also outlines the object of interest, as in Learn, until the step is done. Replaces the second-hint-only 10 s outline. |
| PD-017 | 2026-12-14 | UI/UX, Storyboard, Content spec | Waiting is a request to the partner | Time passes only through the request "Let's wait for 3 minutes": the screen fades out and in. A floating timer fills radially to 99% before the fade and its last 1% in 3 s after it. |
| PD-018 | 2026-12-14 | UI/UX, Storyboard | Clamps open by themselves | A held clamp opens by itself near any attach point (wrong ones too) and closes on it. The tutorial frame for clamps is dropped; the Learn VO explains it. |
| PD-019 | 2026-12-14 | Storyboard | Mistakes need no tutorial frames | The two mistake frames are dropped: the trainee sees a mistake as it happens. Their rules (why-card, scoring, Check undoes a Critical and goes on) move to the board rules. |
| PD-020 | 2026-12-14 | Storyboard, UI/UX | Pause menu taught by one voice line | The tutorial's pause frame is one voice line naming the menu button (VR: controller menu button; web: on-screen pause button or Esc). Done when the line ends. |
| PD-021 | 2026-12-14 | Storyboard | No frame for a partner leaving | The tutorial is solo, so the partner-leaves frame is dropped. Leaving and rejoining belong in the partner storyboard. |
| PD-022 | 2026-12-14 | UI/UX | Web client loads the full scene first | The web client loads the whole 3D scene behind the start screen. A light start page comes only if load times demand it. |
| PD-023 | 2026-12-14 | UI/UX | 4-digit room code | A multiplayer room is joined with a 4-digit numeric code. |
| PD-024 | 2026-12-14 | UI/UX | Partner picks the mode | In multiplayer the partner chooses Learn, Practice or Check. |
| PD-025 | 2026-12-14 | UI/UX, Content spec | Quiz format and when it is offered | Each quiz question is single choice: pick the one correct answer from 4 options, Q2 Connection order included. The pre-quiz is offered on every run, since the app does not identify users. |
| PD-026 | 2026-12-14 | Storyboard, Art & audio | Cars nose to nose at 90° | The cars stand nose to nose at a right angle instead of side by side, giving more room to move around in VR. All minimaps change; T-A01's test image no longer fits. |
| PD-027 | 2026-12-14 | Content spec, Storyboard, UI/UX | Jewellery off first: a ring and a watch | A ring and a watch come off before any PPE goes on. On the web an inventory bar shows both; clicking one opens a menu with Take off. Sources list jewellery first but state no order. |
| PD-028 | 2026-12-14 | Scope, Content spec | Car controls start correct in v1 | In v1 both cars' controls start in the right position. In v1.1 they start wrong: always in Learn, at random in Practice and Check. A manual-gearbox car is v1.1. |
| PD-029 | 2026-12-14 | Storyboard | Trainee checks the donor's controls | The trainee checks the donor car's controls themselves; there is no request to the partner for it. |
| PD-030 | 2026-12-14 | Scope, Content spec | New fault ideas parked for v1.1 | Fault ideas not in the catalogue (frayed cable, a manual with information found nowhere else) and the rotten-egg smell cue (a text cue) move to v1.1. |
| PD-031 | 2026-12-14 | UI/UX | Simplified hood opening | A hood opens with one action at the car's front; there is no release lever inside. The sim teaches jump-starting, not hood opening. |
| PD-032 | 2026-12-14 | Storyboard, Art & audio | Gear in the dead car's trunk | Gloves, glasses and cables start in the dead car's trunk, not on the ground. A new Phase A frame opens the trunk. The trainee lays out the cables and clamps by hand. |
| PD-033 | 2026-12-14 | Content spec | New mistake M14 Wrong connect order | A clamp is connected out of the S06 to S09 order. Minor: the partner comments, and the debrief shows it next to the ideal order. |
| PD-034 | 2026-12-14 | Storyboard, Art & audio, UI/UX | One bare ground bracket | The dead car has one valid ground point, a clearly visible bare bracket. The Learn VO says the sim uses only this one. Painted metal, the fuel line and moving parts stay clampable (M04, M10, M11). |
| PD-035 | 2026-12-14 | UI/UX | Simplified cable physics | Cables drape with simplified physics, so they can end up near the fan or belts by chance (M13). |
| PD-036 | 2026-12-14 | Content spec | M12 covers cranking before the donor ran | M12 Cranking too long or too soon also fires when the dead car is cranked before the donor is started or before a wait has passed since starting it. |
| PD-037 | 2026-12-14 | Storyboard, Art & audio | Cranking while leaning in, sized for comfort | The trainee cranks leaning in at the open driver door. The car is tall enough and the key close enough to the door to reach without bending or a full stretch. To be tested in VR. |
| PD-038 | 2026-12-14 | Content spec, Scope | Two tries to start | In v1 the dead car starts on the second try in every mode, so the wait between tries is always practised. v1.1 randomises the tries in Practice and Check. |
| PD-039 | 2026-12-14 | Content spec | New mistake M15 Too many tries | A fourth crank after three failed tries without a fix. Minor: a starter warning and a partner line. |
| PD-040 | 2026-12-14 | Content spec | Early disconnect is not a mistake | Removing clamps before S12 Run connected ends is not a mistake; the debrief shows S12 as not done. Sources: AAA 3 to 5 min to stabilise, Midtronics 3, RAC 5; Interstate none; no hazard named. |
| PD-041 | 2026-12-14 | Storyboard | Scenario ends with the last clamp off | The scenario ends when the last clamp is off; closing the hoods is not required. |
| PD-042 | 2026-12-14 | UI/UX | VR debrief in pages | The VR debrief has pages: Scores, Mistakes, Path, Quiz. |
| PD-043 | 2026-12-14 | UI/UX | Play again skips the pre-quiz | Play again skips the pre-quiz; the first one is the baseline. |
| PD-044 | 2026-12-14 | Analytics, UI/UX | Analytics only inside a session | Analytics are tied to a session and its 4-digit code. Frames before a session starts and the tutorial record nothing. A solo session also shows its code, so the trainee can look up their results. |
| PD-045 | 2026-12-15 | Storyboard, UI/UX | M03 callout not in Check | M03 Last clamp on the dead battery's −: Check mode shows only the spark. The hydrogen-hazard callout appears in Learn and Practice only. |
| PD-046 | 2026-12-15 | Content spec, Storyboard, Art & audio | Remove M05 Cars touching | M05 Cars touching is removed: the set-up is too rare to teach as a mistake. Its id is retired and not reused. A Learn voice line still says the cars must not touch. |
| PD-047 | 2026-12-15 | Content spec, Storyboard | Gap check folded into the controls check | T-A05 Check the gap is dropped, since the cars can't touch any more. Its "must not touch" line moves into the Learn VO for the dead car's controls. S02 no longer asks for a gap check. |
| PD-048 | 2026-12-15 | Content spec, Storyboard | M07 ends the run in Check | In Check mode, M07 Jumping a damaged/frozen battery ends the run at once. Other Critical mistakes are undone after 3 s. |
| PD-049 | 2026-12-15 | UI/UX, Storyboard | F02 refusal in the partner menu | Refusing to jump a damaged battery (F02, v1.1) is a request in the partner menu, *This battery isn't safe: don't jump it*, not an action on the battery. |
| PD-050 | 2026-12-15 | Art & audio, Storyboard | Realistic low-poly look | The game and its storyboard previews use realistic low-poly 3D: flat-shaded shapes with real-world colours and materials. Large surfaces like asphalt and grass get real textures. Image prompts describe the style in words and name no game. |
| PD-051 | 2026-12-16 | Art & audio, Storyboard | One line after a failed try | ASTVO-029 Didn't catch and ASTVO-030 Wait between tries become one line: “Didn't catch. Always wait a couple of minutes between tries: it lets my car charge yours.” ASTVO-030 is retired. |
| PD-052 | 2026-12-16 | Art & audio, Storyboard | One "now try" line after a wait | ASTVO-024 Donor wait drops its second line (“That's three. Now try yours.”); ASTVO-040 Now you can try plays after every Learn wait. Avoids mixing up three minutes with three tries. |
| PD-053 | 2026-12-16 | UI/UX, Art & audio | One radial fill for timer, crank and inspect | The wait timer, crank ring and inspect fill become one asset, ASTUI-016 Radial fill, with three uses. ASTUI-017 and ASTUI-024 are retired. |
| PD-054 | 2026-12-16 | Storyboard, Art & audio | Mistake sound on every why-card | Every why-card plays ASTSFX-020 Mistake alert: strong for a Critical card, soft for a side card. Check shows no card, so no sting. Added to the Mistakes board rule. |
| PD-055 | 2026-12-16 | Storyboard, Art & audio | Partner reacts to mistakes | The partner reacts to every mistake (ASTANIM-004 Partner gestures): a flinch for a Critical one, a raised hand for a Major or Minor one. Added to the Mistakes board rule. |
| PD-056 | 2026-12-16 | Art & audio, UI/UX | Assets for existing features | New assets for features the storyboard already has: a subtitle bar, a settings screen, a comfort vignette and the VR pointer ray (XR Interaction Toolkit sample). |
| PD-057 | 2026-12-16 | UI/UX | Web loading bar | The web client shows a loading bar while the full scene loads (PD-022), before the start screen. |
