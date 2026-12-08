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
