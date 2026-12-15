# Devlog

One entry per session: what was done · what AI did well · where AI failed · time spent. This log feeds the case study.

---

## 2026-12-08 · Blender MCP setup + first procedural models

**Done**
- Researched ways to make 3D assets through MCP (Meshy, Tripo, Hyper3D Rodin, Hunyuan3D, Unity's generator, Blender MCP servers). Key constraint: this Intel Mac stays on Blender 4.5 LTS (Blender 5.x is Apple Silicon only), so the official Blender Lab MCP (needs 5.1+) and local AI generators (need NVIDIA or Apple Silicon) are out.
- Set up the community MCP for Blender 2.5.0 (setup step 8): reviewed the package first, localhost only, telemetry off, pinned in `.mcp.json`.
- Built a 12 V car battery and red/black jump-lead clamps procedurally with headless Blender Python (`art/blender/`). Battery 1,240 tris; each clamp 1,200 tris. Real-world scale, separate interactive parts (terminals, clamp levers) with pivots, and `Socket_*` snap empties. A fit-check render puts the red clamp on the + post.
- Created the Unity project (setup step 4, partly done) with `unity projects create` from the URP blank template, not linked to Unity Cloud. The command also added `com.unity.pipeline` and Cinemachine and turned on Developer Data diagnostics without being asked; both are noted in `docs/setup.md` for a later decision.
- Set up the official Unity MCP (setup step 7). It is now built into the `unity` CLI (`unity mcp`); the Editor side is the free `com.unity.pipeline` package, which works on a Personal licence. Registered as `unity-editor` in `.mcp.json` with a relative project path, so no home-folder path lands in the public repo.

**What AI did well**
- Found a key setup limit: Blender 5.x drops Intel Macs, so the official Blender MCP won't run here.
- Read the MCP package before installing it and caught that anonymous usage telemetry is on by default.
- Turned the content spec into modelling details: + post thicker than −, `+`/`−` symbols as well as colour, "12V" label for S05, six cell caps.
- Checked its own output by rendering previews and re-importing the FBX, and fixed what it found (washed-out preview lighting, too-thin clamp jaws).
- Smoke-tested the Unity MCP server outside Claude Code before relying on it: handshake OK, 42 tools listed from the open Editor.

**Where AI failed**
- First answer was too narrow: it said Blender MCP "doesn't create art". It corrected this when asked to double-check.
- FBX export bug: "bake space transform" put child snap points in the wrong place. Switched to standard axis export (tick "Bake Axis Conversion" in Unity).
- A stale-matrix bug in the parenting helper put `Socket_Neg` at twice its position. Caught by the FBX round-trip check, not by eye.
- A shell loop with a zsh-only quoting mistake silently rebuilt nothing for one round.

**Not verified yet:** the battery and clamps are now imported into Unity (`unity/Assets/Art/Models/`, with Bake Axis Conversion set by `ArtModelImportDefaults`), but nobody has yet checked in Unity that `Socket_Pos` sits on the + post and `Socket_Jaw` lands on it.

**Time:** about 1 h of session time (research + setup + models), plus the Unity project and Unity MCP setup.

---

## 2026-12-08 · Product plan (BRD) + storyboard tooling

**Done**
- Drafted the product plan, `docs/brd.md` v0.1, interview-style: §1 business goal (three success metrics, no deadline metric) and §2 general overview (pitch, users, platforms, v1 scope). The other sections are templates. The order of work is now storyboard → features → architecture.
- Chose draw.io for the storyboard: free, imports images, can be driven by scripts, exports PNG.
- Built a template-based storyboard pipeline: a hand-edited `frame-template.drawio` (frame layout + minimap symbols) and `beats.toml` (one entry per beat) are combined by `tools/storyboard/build_storyboard.py` into a generated `storyboard.drawio` and one PNG per beat. Each frame has a first-person image with highlight callouts, a top-down minimap in metres, and what the trainee sees, hears and does in Learn / Practice / Check mode.
- First beat: T-A01 "Put on the gloves". Decided that in VR touching the gloves puts them on instantly, and that gloves and glasses can go on in either order. Car layout (side by side or nose to nose) is still open.
- Added `tools/storyboard/generate_images.py` to make storyboard images with Google Gemini through the API. It estimates the cost before a run (`--dry-run`), reads the key from the git-ignored `.env` without printing it, and saves a JSON record per image (model, prompt, interaction id, token usage, cost).
- Generated the first test image, `TEST01` (about $0.05). The prompts were revised afterwards (camera height and field of view, unbranded cars, nose-to-nose layout), so `TEST01.json` holds the older prompt. The script has since switched to JPEG output to keep the repo small.

**What AI did well**
- Tested the template pipeline the way a person would use it: edited the template by hand, rebuilt, checked the change appeared in the exported image, then reverted the test edit.
- Made image costs visible up front and recorded per image, so every AI image is reproducible and creditable.

**Where AI failed**
- Suggested keeping the Gemini key in an ignored `.env` file without pointing out that Claude Code could still read it. The maintainer caught this; `.claude/settings.json` now denies reads of `.env` files.
- A fix to the legend symbol size was lost when the template was regenerated, and had to be redone.
- Exported storyboard PNGs are about 880 KB each, which adds up if every frame is committed. Smaller exports are still to do.

**Time:** not recorded.

---

## 2026-12-08 · MCP test: low-poly sedan + night parking lot

**Done**
- Tested the Blender and Unity MCPs together. Built a low-poly blue sedan live in Blender (562 tris: body plus four separate wheels, glowing head- and taillights) in its own Blender scene, so the battery/clamp scene stayed untouched. Exported as FBX and imported into Unity with Bake Axis Conversion; it now lives at `unity/Assets/Art/Models/Sedan/Sedan.fbx`.
- Built `Assets/Scenes/NightParkingLot.unity` through the Unity MCP: an asphalt lot with two rows of eight stalls, wheel stops, curbs, two light poles, moonlight and a night post-processing profile. Unity's console showed no errors or warnings.

**What AI did well**
- Kept the existing Blender scene separate and untouched.
- Checked its work with captures and the bounding box instead of assuming the import was right.
- When asked about keeping Blender sources, recommended a Python build script over a `.blend` file, to match the existing pipeline and keep diffs readable.

**Where AI failed**
- The first GLB export also picked up clamp objects selected in the other Blender scene. Re-exported, scoped to the sedan scene.
- Resetting the instance rotation in Unity discarded the importer's axis fix and laid the car on its side. Fixed by keeping the importer's root rotation and adding the yaw on top.
- The first lighting pass was too dark, with the poles out of frame.

**Open:** the sedan and the scene have no source script in the repo (the Blender scene wasn't saved), so neither can be rebuilt yet. `NightParkingLot` isn't in the build settings.

**Time:** about 15 min.

---

## 2026-12-14 · Storyboard review round 1 (PD-011 to PD-044)

**Done**
- Added `tools/storyboard/feedback.html`, a local page for writing storyboard review notes one at a time (optional frame id + note). Notes are saved in the browser as you type, with an optional mirror file, a visible save status and Markdown/JSON export. Its frame list now matches storyboard v0.3.
- Turned the maintainer's 35 review notes into 34 decision-log entries (PD-011 to PD-044), confirmed them, logged them, then applied them to the content spec (v0.4), the BRD, the asset list (v0.3) and `beats.toml`.
- Storyboard v0.3 (68 frames):
  - The shared-mechanics row is now a skippable solo tutorial (T-T01 to T-T08). Mistake and hint rules moved to the board rules.
  - The cars are nose to nose at a right angle, and every minimap was redone for that layout.
  - Jewellery comes off first, and the gear is in the dead car's trunk (new frame T-A02 Open the trunk).
  - Time passes only when the trainee asks the partner to wait.
  - New mistakes: M14 Wrong connect order and M15 Too many tries.
  - Analytics are recorded only inside a session; a solo session also gets a 4-digit code.

**What AI did well**
- Followed the confirm → log → change order. It asked about the ambiguous notes and proposed defaults instead of guessing silently.
- Did the bulk `beats.toml` rework with one scripted pass that fails on any edit it can't apply exactly once. The build's id/name checks then caught the remaining bare ids.

**Where AI failed**
- Read PD-011 as allowing analytics outside a session. The maintainer corrected this (PD-044).
- The full-board PNG export used for checking the minimaps came out distorted (the drawio renderer ran out of tile memory). A small sample board had to be built to check the minimaps properly.

**Time:** not recorded.

---

## 2026-12-15 · Storyboard open decisions (PD-045 to PD-049)

**Done**
- Resolved all four open decisions and logged them (PD-045 to PD-049): the F02 refusal stays a partner-menu request; the M03 hydrogen callout is not shown in Check; M05 Cars touching is removed (its id is retired); M07 ends a Check run.
- Removing M05 also made the gap check redundant. T-A05 was dropped, its line merged into the dead car's controls voice-over, and Phase A renumbered. Storyboard v0.4 has 66 frames; content spec v0.5, asset list v0.4.

**What AI did well**
- Traced M05 through every artifact (spec, asset list, tutorial requests, frames) before proposing the removal, so the redundant gap check came up in the draft entries rather than after.

**Where AI failed**
- Its first scripted pass stopped on a false alarm (its own comment mentioned the removed id); the guard was narrowed to non-comment lines.

**Time:** not recorded.

---

## 2026-12-15 · Storyboard frame previews (PD-050)

**Done**
- Logged PD-050: the game and its storyboard use low-poly 3D with natural, real-world colours. The prompts describe the style in words and name no game.
- Rewrote `docs/storyboard/prompts.json`: a shared style and scene description (the L layout, the neighbour, the gear, the batteries) and one prompt per frame built from its `shot`.
- Made a style key image, `STYLE01`, in four tries: smooth cars, then chunky cars, then a top-down view for the L layout, then an edit moving the blue car back. Every frame uses it as a reference image so the cars and the neighbour stay consistent.
- Generated all 66 frame previews, linked them in `beats.toml` and rebuilt the board. The first batch stopped after 19 frames with HTTP 429 (the Gemini project hit its monthly spending cap); the maintainer raised the cap and the other 47 ran without failures. Cost: $3.91 ($0.20 key images, $3.70 frames).
- Regenerated 8 frames that had made-up UI labels ($0.45) after adding a no-extra-text rule to the shared prompt; T-T06 now shows only the real request and T-P05 placeholder answers. Total spend: $4.36.

**What AI did well**
- Staged the spend: one cheap key image to approve before 66 frames, and an image edit (not a new image) to fix the car position while keeping the rest.
- Kept every image reproducible: prompts in `prompts.json`, a sidecar per image, and `STYLE01-base` kept as the source of the `STYLE01` edit.

**Where AI failed**
- The first batch run passed 66 ids as one argument (zsh does not split an unquoted variable). The script refused before calling the API, so nothing was spent.
- The model added UI labels the shots don't ask for (T-T02, T-T05, T-A06, T-C03, T-X15), one of them misleading (T-C06 tells the trainee to put the clamp on the inner fender), made up partner-menu items (T-T06) and quiz answers (T-P05, T-E01), and drew most two-car views as a V rather than the L layout.
- `sips` ignored the crop offset and the Swift toolchain failed, so a headless Blender script did the image cropping and the review contact sheet.

**Time:** not recorded.
