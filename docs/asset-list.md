# Asset list

Every asset the storyboard mentions, one row each, grouped by type ([PD-008](product-decision-log.md)).

- **IDs:** `AST<TYPE>-<three digits>`, e.g. `AST3D-001`. IDs are never reused or renumbered.
- **Names:** wherever the storyboard mentions an asset, it gives the ID followed by the name exactly as written here: "AST3D-005 Work gloves". IDs are for tools and AI, names are for people. The storyboard build (`tools/storyboard/build_storyboard.py`) warns about an unknown ID or a name that differs from this list.
- **Reuse first:** before adding an asset, check whether an existing one can do the job (one confirm chime for every confirmation, one cursor for every hover). Variants of one asset (bare and gloved hands) stay one row, described in Notes.
- **Credits:** every third-party or AI-generated asset also goes into `CREDITS.md` (licence + source) once it exists.
- **Style:** realistic low-poly 3D: flat-shaded shapes with real-world colours and materials; large surfaces like asphalt and grass get real textures (PD-050).
- **v1.1:** assets needed only by the v1.1 faults (F01–F04) say so in Notes.
- **Status:** v0.5 (2026-12-16), updated for the trainee storyboard v0.4 (PD-011 to PD-050) and the asset review (PD-051 to PD-057). The partner and trainer-dashboard storyboards will add their own rows.
- **Retired:** a row whose asset a decision made unnecessary moves to [Retired](#retired), with the decision in Notes. Its ID is not reused.

| Type | Keyword | What it covers |
|---|---|---|
| 3D models | `AST3D` | Meshes with materials: cars, props, characters, environment |
| Animations | `ASTANIM` | Character and object animations |
| Visual effects | `ASTVFX` | Shaders, particles and highlights |
| Sound effects | `ASTSFX` | Sounds and ambience |
| Voice-over | `ASTVO` | Recorded or TTS voice lines (subtitles come with each line) |
| UI | `ASTUI` | HUD, menus, icons, cursors, screen-space markers |
| Music | `ASTMUS` | Music, if any |

Haptics are not assets: they use Meta's standard system patterns (see the board rules in the storyboard).

## 3D models

| ID | Name | What it is | Planned source | Notes |
|---|---|---|---|---|
| AST3D-001 | Dead car | Grey hatchback with the flat battery; hood, trunk, driver door, passenger door and glovebox open | AI 3D + Blender pipeline | Headlights on / off. The trunk holds the gear (PD-032). Tall enough, with the key close to the driver door, to crank leaning in without bending or a full stretch (PD-037). Inside: AST3D-010 Car battery, AST3D-011 Engine bay, AST3D-012 Car interior |
| AST3D-002 | Donor car | Blue sedan with the good battery; hood opens, driver window down | AI 3D + Blender pipeline | Inside: AST3D-010 Car battery, AST3D-011 Engine bay, AST3D-012 Car interior |
| AST3D-003 | Partner avatar | The donor car's owner, also the voice of the Learn guidance | AI 3D + Blender pipeline | Used for the human and the scripted partner |
| AST3D-004 | Trainee hands | First-person hands in VR | TBD | Bare and gloved variants (glove material swap) |
| AST3D-005 | Work gloves | Pair of work gloves, in the dead car's trunk | AI 3D + Blender pipeline | |
| AST3D-006 | Safety glasses | Clear safety glasses | AI 3D + Blender pipeline | |
| AST3D-007 | Jumper cables | Red and black cables with four clamps | Procedural clamps (`art/blender/build_clamp.py`) + runtime rope | Coiled and laid-out states are the same asset. Clamps carry + / − symbols. A held clamp opens by itself near an attach point (PD-018). Simplified rope physics: a lead can drape into the fan zone (PD-035) |
| AST3D-008 | Wristwatch | Metal watch on the trainee's left wrist | TBD | Comes off before the PPE goes on (PD-027) |
| AST3D-009 | Parking lot | The environment: asphalt with bay lines, grass verges, evening lighting | TBD | Real textures on the asphalt and grass (PD-050) |
| AST3D-010 | Car battery | 12 V battery: + / − terminals with red / black caps that flip open, a 12 V label | Procedural (`art/blender/build_battery.py`) | One model in both cars. v1.1 variants: corroded + terminal (F01), cracked, frosted or swollen case (F02) |
| AST3D-011 | Engine bay | Engine block with a bare ground bracket, fuel line, radiator fan, drive belt and pulleys, painted inner fender and strut tower | Procedural (interactive parts) + AI 3D | One layout for both cars (mirrored in the donor). The bracket is the only bare metal and is clearly visible (PD-034). The fuel line must be visible and clampable (M10) |
| AST3D-012 | Car interior | Driver's area: steering wheel, ignition key, parking brake, automatic gear lever, headlight switch, dashboard lights and warning lights | AI 3D + Blender pipeline | One interior for both cars. Dashboard: lit, dim, flickering; warning lights: blown fuse (M01), starter temperature (M12) |
| AST3D-013 | Owner's manual | Booklet in the dead car's glovebox; opens at the jump-starting page (battery, ground point, 12 V, hybrid warning) | AI 3D + in-house page texture | v1.1 page variant: remote jump points (F04) |
| AST3D-014 | Trainee avatar | Head and hands of the trainee, as the human partner sees them | TBD | Partner's view only |
| AST3D-015 | Wire brush | Small wire brush in the trunk with the gear | AI 3D + Blender pipeline | v1.1 (F01) |
| AST3D-016 | Jump post cover | A flip-up plastic cover with a + symbol over a red jump post, and a bare ground stud | Procedural | v1.1 (F04) |
| AST3D-017 | Ring | Metal ring on the trainee's left hand | TBD | Comes off before the PPE goes on (PD-027). Web client: shown in ASTUI-001 Inventory bar |

## Animations

| ID | Name | What it is | Planned source | Notes |
|---|---|---|---|---|
| ASTANIM-001 | Partner idle | Standing idle; turns to face the trainee when they come within 3 m | TBD | Human and scripted partner |
| ASTANIM-002 | Partner walk and wave | Walks from the donor's driver door to its front corner and waves | TBD | Scenario intro |
| ASTANIM-003 | Partner gets in and out | Gets into the donor, turns the key, gets out | TBD | |
| ASTANIM-004 | Partner gestures | Talk, point toward a hood, flinch, raise a hand, thumbs-up | TBD | Talk and point for hints; a flinch for a Critical mistake, a raised hand for a Major or Minor one (PD-055); thumbs-up at the end |
| ASTANIM-005 | Hinge open | Hoods, the trunk, doors, the glovebox and the jump post cover swing open | Scripted | One script for every hinged part |
| ASTANIM-007 | Engine running | Fan and belt spin, slight engine shake; stall | Scripted | Both cars |
| ASTANIM-008 | Cable whip | A clamp ripped off a pulley, the cable whipping; a cable tugged by a belt | Runtime rope + scripted impulse | M11, M13 |
| ASTANIM-009 | Battery bulge | The battery case swells | Blend shape | v1.1 (M07 with F02) |

## Visual effects

| ID | Name | What it is | Planned source | Notes |
|---|---|---|---|---|
| ASTVFX-001 | Learn outline | Green outline on the current object of interest (Learn only) | Shader | Red variant marks a faulty clamp or a cable in the danger zone |
| ASTVFX-002 | Idle rings | Three rings that shrink onto the object of interest after 30 s idle (Learn only) | Shader / screen-space effect | Board rule: Learn idle nudge |
| ASTVFX-003 | Standpoint ring | Flat white ring on the ground at each of the 7 work spots | Decal | Pulses green on the next spot in Learn; also the VR teleport landing marker and the cable drop area (Learn) |
| ASTVFX-004 | Teleport arc | VR teleport arc | XR Interaction Toolkit sample | |
| ASTVFX-005 | Spark | Electrical spark at a contact point | Particles | Small: last connection, M03, M08. Large: M01, M02 (shower) |
| ASTVFX-006 | Hot metal glow | Clamp jaws glowing orange | Shader | M02 |
| ASTVFX-007 | Battery haze | Faint haze or shimmer above a battery | Particles | Haze above a damaged battery (F02, v1.1), vapour (M07), hydrogen shimmer (M03). The F02 smell is a text cue in ASTUI-018 Notice (PD-030) |
| ASTVFX-008 | Exhaust vapour | Light exhaust vapour from a running car | Particles | Both cars |
| ASTVFX-009 | Danger zone | Red-hatched volume around the fan and belts | Shader | Learn only |
| ASTVFX-010 | Scene dim | The world freezes and dims behind a panel | Post-process | Critical why-cards and the pause menu |
| ASTVFX-011 | Warning flash | Brief orange flash at the edges of the view | Screen-space effect | M09 |
| ASTVFX-012 | Glasses overlay | Thin frame edge at the top of the view and a slight tint while the glasses are on | Screen-space effect | VR and web client |
| ASTVFX-013 | Headlight glow | Dim glow of the dead car's headlights on the ground ahead | Light + decal | Goes out when the lights are switched off |
| ASTVFX-014 | Screen fade | The view fades out and back in | Post-process | While a wait passes (PD-017), and the 1 s return to the start spot after the scenario |
| ASTVFX-015 | Comfort vignette | Darkens the edges of the view while it turns smoothly (VR) | XR Interaction Toolkit sample | On / off in ASTUI-028 Settings screen (PD-056) |
| ASTVFX-016 | Pointer ray | Ray from a VR controller for pointing at buttons, the partner and objects; a dot where it hits | XR Interaction Toolkit sample | VR only (PD-056) |

## Sound effects

| ID | Name | What it is | Planned source | Notes |
|---|---|---|---|---|
| ASTSFX-001 | Evening ambience | Distant traffic and light wind, looped | TBD | |
| ASTSFX-002 | Fabric rustle | Short rustle when gear is picked up, put on or put down | TBD | Gloves and any gear put down. The glasses use ASTSFX-006 Small click |
| ASTSFX-003 | Confirm chime | Soft chime for any confirmed action | TBD | Reuse for every confirmation |
| ASTSFX-004 | Footsteps | Footsteps on asphalt on arriving at a spot | TBD | |
| ASTSFX-005 | Inspect tick | Soft tick when an inspection registers | TBD | |
| ASTSFX-006 | Small click | Small plastic or metal click | TBD | Glasses, watch clasp, switches, terminal caps, glovebox latch, covers |
| ASTSFX-007 | Rubber thud | Thud and rattle of the cables being put down | TBD | Also any rubber object dropped |
| ASTSFX-008 | Clamp snap | Spring snap and metal click when a clamp attaches | TBD | |
| ASTSFX-009 | Clamp release | Clack when a clamp comes off, or a metal object is put down | TBD | |
| ASTSFX-010 | Car door | Car door opening and closing | TBD | Also the trunk lid. No door chime (flat battery) |
| ASTSFX-011 | Hood open | Latch clunk and hinge creak | TBD | Both hoods |
| ASTSFX-012 | Page flip | Pages turning | TBD | |
| ASTSFX-013 | Starter crank | Starter motor cranking | TBD | Variants: normal, slow and labouring (F03), rising whine when held too long (M12) |
| ASTSFX-014 | Starter click | A click with no crank | TBD | M04, M06, F01 |
| ASTSFX-015 | Engine | Engine catching, rough then a steady idle (loop); stall | TBD | Both cars |
| ASTSFX-016 | Spark | Electrical spark | TBD | Variants: tiny crackle (last connection), sharp crack + buzz (M01), big spark and hiss (M02) |
| ASTSFX-017 | Battery hiss | Hiss of vapour from a damaged battery | TBD | F02 (v1.1), M07 |
| ASTSFX-018 | Cable impact | A clamp banging on the hood, a cable whipping or being tugged | TBD | M11, M13 |
| ASTSFX-019 | UI click | Panel and menu button press | TBD | |
| ASTSFX-020 | Mistake alert | Sting when a why-card opens | TBD | Plays with every why-card: strong for a Critical card, soft for a side card. None in Check, which shows no card (PD-054) |
| ASTSFX-021 | Wire brush | Scrubbing with a wire brush | TBD | v1.1 (F01) |

## Voice-over

All lines are spoken by the partner (AST3D-003 Partner avatar). A Practice hint replays the Learn line of the current step.

| ID | Name | What it is | Planned source | Notes |
|---|---|---|---|---|
| ASTVO-001 | Gloves on | "Gloves on first. Battery acid and sparks can burn your hands." | TTS | |
| ASTVO-002 | Glasses on | "Now the glasses. Battery acid and sparks go for the eyes." | TTS | |
| ASTVO-003 | Jewellery off | "Before we touch anything: ring and watch off. Metal on a battery terminal can short and burn you." | TTS | |
| ASTVO-005 | Dead car controls | "Close is fine, but the cars must never touch. Now: engine off, handbrake on, and in Park. Check all three." | TTS | Opens with the no-touching line (PD-047) |
| ASTVO-006 | Lights tip | "Tip: lights off too, so all the power goes to starting." | TTS | |
| ASTVO-007 | Donor controls | "Same for my car. Have a look through the window." | TTS | |
| ASTVO-008 | All set on my side | "All set on my side." | TTS | Scripted partner, after the donor check |
| ASTVO-009 | Cable check | "Check the cables: no cuts, no bare wire, clean clamps." | TTS | |
| ASTVO-010 | Dead car hood | "Now the hoods. Yours first." | TTS | |
| ASTVO-011 | Donor hood | "And mine. It's unlatched." | TTS | |
| ASTVO-012 | Manual | "Always check the manual first. It shows where to connect on this car." | TTS | |
| ASTVO-013 | Battery check | "Check the battery: no cracks, leaks or bulges, and no rotten-egg smell. And it must say 12 volts." | TTS | |
| ASTVO-014 | Donor label | "Both batteries must be 12 volts. Check mine too." | TTS | |
| ASTVO-015 | Lay out the cables | "Bring the cables over and lay them out. Keep the clamps apart." | TTS | |
| ASTVO-016 | Red on dead + | "Red goes on plus. Start with your battery, the dead one. Bring the clamp close and it opens by itself." | TTS | |
| ASTVO-017 | Red on donor + | "Other red end on my battery's plus." | TTS | |
| ASTVO-018 | Black on donor − | "Now black, on my battery's minus." | TTS | |
| ASTVO-019 | Black to ground | "Last one: the bare bracket on your engine, away from the battery. Not the minus terminal. Here it's the only bare metal you can use." | TTS | |
| ASTVO-020 | Cable route | "Keep the cables away from the fan and belts. They can catch." | TTS | |
| ASTVO-021 | Ask me to start | "All four on. Now ask me to start my car first." | TTS | |
| ASTVO-022 | Starting it now | "Starting it now." | TTS | Scripted partner's answer to *Start your engine* |
| ASTVO-023 | Cables first | "Cables first?" | TTS | Declining a request; the human partner's fixed reason too |
| ASTVO-024 | Donor wait | "Give it three to five minutes. Ask me, and we'll wait." | TTS | ASTVO-040 Now you can try follows the wait (PD-052) |
| ASTVO-026 | Reach in | "Reach in for the key. Short tries only." | TTS | |
| ASTVO-027 | Crank | "Turn and hold, but no more than five seconds." | TTS | |
| ASTVO-028 | Come on | "Come on…" | TTS | Scripted partner, while cranking |
| ASTVO-029 | Didn't catch | "Didn't catch. Always wait a couple of minutes between tries: it lets my car charge yours." | TTS | Merged with ASTVO-030 Wait between tries (PD-051) |
| ASTVO-031 | Stop after three | "That's three. Let's stop and check the cables." | TTS | |
| ASTVO-032 | It's alive | "It's alive!" | TTS | |
| ASTVO-033 | Run connected | "Leave both running and connected for a few minutes. Ask me, and we'll wait." | TTS | |
| ASTVO-034 | Black off ground | "Now in reverse. Black off the metal first." | TTS | |
| ASTVO-035 | Black off donor − | "Then black off my minus." | TTS | |
| ASTVO-036 | Red off donor + | "Red off my plus." | TTS | |
| ASTVO-037 | Red off dead + | "And last, red off your plus. Keep the clamps apart." | TTS | |
| ASTVO-038 | Aftercare | "Nice work. Drive it for twenty minutes or so, not just idling, and get the battery tested." | TTS | |
| ASTVO-039 | Scenario intro | "Hey! Your car won't start? Looks like the lights were on all night. My car's right here. Got cables in your trunk? Let's do it properly." | TTS | Mode endings: Learn "I'll tell you each step as we go." · Practice "Ask me if you get stuck." · Check "Show me what you know. I won't help this time." |
| ASTVO-040 | Now you can try | "Now you can try." | TTS | Learn, after every wait (PD-052) |
| ASTVO-041 | Wrong terminal | "Whoa, wrong terminal!" | TTS | M01 |
| ASTVO-042 | Keep them apart | "Keep them apart!" | TTS | M02 |
| ASTVO-043 | Cables not all on | "Hang on, the cables aren't all on." | TTS | M06 |
| ASTVO-044 | PPE reminder | "Ring and watch off, gloves and glasses on. Then the clamps." | TTS | M09 |
| ASTVO-045 | Not the fuel line | "Stop! Not the fuel line!" | TTS | M10 |
| ASTVO-046 | Kill it | "Whoa! Kill it!" | TTS | M11 |
| ASTVO-047 | Cook the starter | "Easy, you'll cook the starter." | TTS | M12 |
| ASTVO-048 | Cable near the fan | "Cable! Get it clear of the fan!" | TTS | M13 |
| ASTVO-050 | Ground on paint | "The black clamp is on paint. Move it to bare metal." | TTS | Learn, after three failed tries caused by M04 |
| ASTVO-051 | Corroded terminal | "See the white crust? Clean the terminal and clamp it again." | TTS | v1.1 (F01) |
| ASTVO-052 | Cracked battery | "Look at that crack. Never jump a damaged battery." | TTS | v1.1 (F02) |
| ASTVO-053 | Look closely | "Look closely at that battery." | TTS | v1.1 (F02 hint) |
| ASTVO-054 | Good call | "Good call. I'll call a tow." | TTS | v1.1 (F02 refusal) |
| ASTVO-055 | Five more minutes | "It's turning slowly. Give my car five more minutes." | TTS | v1.1 (F03) |
| ASTVO-056 | Check the manual | "Can't see the battery? Check the manual." | TTS | v1.1 (F04) |
| ASTVO-057 | Gear in the trunk | "Gloves, glasses and cables are in your trunk. Open it up." | TTS | |
| ASTVO-058 | Let's wait | "Sure. Let's give it three minutes." | TTS | Scripted partner's answer to *Let's wait for 3 minutes* |
| ASTVO-059 | Tutorial intro | "Hi, I'm your neighbour. Before we fix a car, let me show you how things work here." | TTS | Tutorial |
| ASTVO-060 | Tutorial move | VR: "Push the stick forward, aim at a ring and let go." · Web client: "Click or tap a ring to walk there." | TTS | Tutorial; one line per platform |
| ASTVO-061 | Tutorial arrow | "See the arrow at the edge? It points to what's next. Turn toward it." | TTS | Tutorial |
| ASTVO-062 | Tutorial inspect | "To check something, look at it up close until the circle fills." | TTS | Tutorial |
| ASTVO-063 | Tutorial pick up | "Now pick the cables up, carry them over here and put them down." | TTS | Tutorial |
| ASTVO-064 | Tutorial ask | "Need me? Use the buttons next to me; I'll answer, then do it. If a friend plays me, just talk to them. In Practice you can ask me what's next." | TTS | Tutorial |
| ASTVO-065 | Tutorial wait | "Some things take minutes. Ask me to wait, and we skip ahead." | TTS | Tutorial |
| ASTVO-066 | Tutorial pause | VR: "Need a break? Press the menu button on your left controller." · Web client: "Need a break? Use the pause button at the top right, or Esc." Both end: "That's it. Let's go!" | TTS | Tutorial; one line per platform |
| ASTVO-067 | Wrong order | "Hold on. Reds first, then black on my minus, then your engine." | TTS | M14 |

## UI

| ID | Name | What it is | Planned source | Notes |
|---|---|---|---|---|
| ASTUI-001 | Inventory bar | HUD bar with the ring, the watch, the gloves and the glasses, each shown as on or off (web client) | 2D, in-house | Clicking the ring or watch opens ASTUI-022 Action pop-up with *Take off* (PD-027) |
| ASTUI-002 | Contextual cursor | Desktop cursor that shows the action on hover (*Put on*, *Attach*…) | 2D, in-house | Web client on desktop only; mobile has no cursor |
| ASTUI-003 | Navigation arrow | Screen-edge arrow toward an off-screen object of interest; pulses on idle (Learn only) | 2D, in-house | Board rule: navigation arrow |
| ASTUI-004 | Menu panel | The light-blue floating panel that holds every menu screen | 2D, in-house | VR: world-space at chest height; web client: 2D overlay on the 3D scene |
| ASTUI-005 | Start screen | Title, *Start*, *Play tutorial* and the training disclaimer | 2D, in-house | On ASTUI-004 Menu panel |
| ASTUI-006 | Play choice | *Solo* / *With a partner* | 2D, in-house | On ASTUI-004 Menu panel |
| ASTUI-007 | Room screen | Create a room (4-digit code) or enter a code (number keypad); *Partner connected* | 2D, in-house | On ASTUI-004 Menu panel |
| ASTUI-008 | Mode cards | Learn, Practice and Check cards with a one-line description each | 2D, in-house | On ASTUI-004 Menu panel; the partner console has the same cards |
| ASTUI-009 | Quiz screen | One question, 4 single-choice answers, *Skip (I don't know)*, progress; before the whole pre-quiz is skipped, a notice with *Skip anyway* / *Back* | 2D, in-house | On ASTUI-004 Menu panel; pre-quiz and post-quiz |
| ASTUI-010 | Debrief screen | Scores per objective, mistakes with why-cards, path vs ideal, quiz before vs after, the session code | 2D, in-house | On ASTUI-004 Menu panel. VR: pages Scores · Mistakes · Path · Quiz (PD-042) |
| ASTUI-011 | Real-world card | The one-page checklist to keep, with a QR code (VR) or a link and *Download* (web client); buttons *Play again*, *Change mode*, *Quit* | 2D, in-house | Also a standalone page the QR code opens |
| ASTUI-012 | Pause menu | *Resume*, *Restart*, *Settings*, *Quit*; hints used (Practice); the session code | 2D, in-house | On ASTUI-004 Menu panel. *Settings* opens ASTUI-028 Settings screen |
| ASTUI-013 | Request menu | Small floating menu next to the partner with the requests that make sense now | 2D, in-house | Includes *Let's wait for 3 minutes* (PD-017) and, with F02 in v1.1, *This battery isn't safe: don't jump it* (PD-049) |
| ASTUI-014 | Why-card | Mistake card: what happened, why it matters, objective | 2D, in-house | Critical: centred with *Got it*; Major / Minor: side card for 8 s |
| ASTUI-015 | Control hint card | First-move controls: VR thumbstick picture; web client *“Click or tap a ring to move”* | 2D, in-house | |
| ASTUI-016 | Radial fill | Small radial icon that fills to show progress | 2D, in-house | One asset, three uses (PD-053): the wait timer above a car's hood (to 99 % before the fade, the last 1 % in 3 s after it; PD-017), the crank ring around the key over 5 s (Learn), the inspect fill at an object over 1.5 s (PD-014). World-space in VR |
| ASTUI-018 | Notice | Short banner at the top of the view | 2D, in-house | Partner left (partner storyboard); the F02 rotten-egg smell as a text cue (v1.1, PD-030) |
| ASTUI-019 | Hazard callout | World-space warning label over a hazard | 2D, in-house | *Hydrogen gas* (M03; Learn and Practice only, PD-045), *Stop. This battery is damaged.* (M07), *Fuel line: fire risk* (M10) |
| ASTUI-020 | Hand slot | The held object, at the lower right of the view (web client) | 2D, in-house | |
| ASTUI-021 | Web HUD buttons | Pause (top right), *Skip*, *Back* (web client) | 2D, in-house | |
| ASTUI-022 | Action pop-up | Small menu next to a clicked object (*Move clear*, *Take off*) | 2D, in-house | Web client |
| ASTUI-023 | Partner console | The partner's checklist, live events and controls | 2D, in-house | Specified in the partner storyboard |
| ASTUI-025 | Tutorial prompt | *Play the tutorial?* with *Play tutorial* and *Skip* | 2D, in-house | On ASTUI-004 Menu panel, at every launch (PD-011) |
| ASTUI-026 | Session code | The 4-digit session code with *Look up your results with this code* | 2D, in-house | Shown when a solo session starts, in ASTUI-012 Pause menu and ASTUI-010 Debrief screen (PD-044) |
| ASTUI-027 | Subtitle bar | The text of every voice line, with the speaker's name | 2D, in-house | Always shown, no off switch (board rule; PD-056). VR: world-space just below the view centre; web client: bottom of the screen |
| ASTUI-028 | Settings screen | Snap or smooth turn, ASTVFX-015 Comfort vignette on / off, volume; VR: haptics on / off and intensity | 2D, in-house | On ASTUI-004 Menu panel, opened from ASTUI-012 Pause menu (PD-056) |
| ASTUI-029 | Loading bar | Progress bar while the web client loads the full scene | 2D, in-house | Web client only, before ASTUI-005 Start screen (PD-057) |

## Music

No music is planned for v1: the scene uses ASTSFX-001 Evening ambience.

| ID | Name | What it is | Planned source | Notes |
|---|---|---|---|---|

## Retired

Assets a decision made unnecessary. Their IDs are not reused.

| ID | Name | What it was | Why retired |
|---|---|---|---|
| ASTANIM-006 | Cable uncoil | The coil drops and lays out with the four clamps apart | The trainee lays the cables out by hand (PD-032) |
| ASTANIM-010 | Donor backs up | The donor rolls back 0.5 m | M05 Cars touching was removed (PD-046) |
| ASTVO-004 | Gap check | "First, the cars. Close is fine, but they must not touch." | Merged into ASTVO-005 Dead car controls (PD-047) |
| ASTVO-025 | Time call-outs | "That's two minutes." · "Three minutes, give it a go." · "One minute." … | Time passes only through a wait request (PD-017) |
| ASTVO-030 | Wait between tries | "Always wait a couple of minutes between tries. It lets my car charge yours." | Merged into ASTVO-029 Didn't catch (PD-051) |
| ASTVO-049 | I'll back up | "Oops, too close. I'll back up." | M05 Cars touching was removed (PD-046) |
| ASTUI-017 | Crank ring | Ring around the key that fills over 5 s (Learn) | Merged into ASTUI-016 Radial fill (PD-053) |
| ASTUI-024 | Inspect fill | Small radial icon at the object that fills over 1.5 s while it is being inspected | Merged into ASTUI-016 Radial fill (PD-053) |
