# JumpStart (repo: jumpstart-xr)

Co-op trainer for **jump-starting a car from a donor car**. A trainee (Meta Quest VR or desktop WebGL) does the hands-on work. A partner/instructor in the browser plays the donor car's owner and runs an instructor console. Solo players get a scripted partner. Mistakes have visible, explained consequences. Each session ends with a debrief and a real-world card. Anonymous session analytics go to a .NET backend with a Blazor admin.

Non-commercial showcase project.

## Stack
- Unity 6 LTS, URP ([ADR-0004](docs/adr/0004-urp-render-pipeline.md)) · XR Interaction Toolkit 3 + OpenXR (Meta Quest) · Input System
- Photon Fusion 2, Shared Mode (see [ADR-0001](docs/adr/0001-photon-fusion-2-shared-mode.md))
- Backend: ASP.NET Core minimal API (.NET 10 LTS) + EF Core + PostgreSQL + Blazor admin, Docker
- Art: AI-generated 3D (Meshy/Tripo), optimized by a Claude-driven Blender pipeline. Precise interactive parts are built procedurally.
- Licence: Apache-2.0. All docs, code and commits are in English. Root namespace: `JumpStart.*`

## Repo layout
```
/unity      Unity 6 project (procedure engine + electrical model are pure C#, no MonoBehaviour deps).
            Exported models live in unity/Assets/Art/Models only
/backend    ASP.NET Core API + Blazor admin + tests
/art        Blender scripts, source files, preview renders and reports (no paid assets, no exported copies)
/docs       content spec, UX flows, ADRs, devlog, case-study drafts
```

## Task management
- Backlog and tickets live on Trello: https://trello.com/b/cDVGuERC/jump-start (use the Trello MCP connector).
- Columns: Backlog → To do → In progress → Ready for review → Ready for QA → Done.
- Each card is one ticket that fits in one session. Bigger topics are split into subtasks (checklists or child cards).

## Dev environment
- **Intel Mac** (i9, 32 GB, macOS 15) with no Quest Link. VR logic is built in the XR Device Simulator and the edit-mode tests. Build-and-run to the Quest 3/3S over USB 1–2×/week.
- Unity Personal licence. Unity is installed via Hub at `/Applications/Unity/Hub/Editor/<version>/`.

## How to run things
> Paths and versions are filled in as Week 0 setup lands. Update this section when they change.

```bash
# Unity edit-mode tests (headless; the editor for this project must be closed)
UNITY=/Applications/Unity/Hub/Editor/6000.3.29f1/Unity.app/Contents/MacOS/Unity
"$UNITY" -batchmode -nographics -projectPath unity -runTests -testPlatform EditMode -testResults build/editmode-results.xml -logFile -

# Unity WebGL build (build script TBD in M1)
"$UNITY" -batchmode -nographics -quit -projectPath unity -executeMethod JumpStart.Editor.BuildScript.WebGL -logFile -

# Procedural art (Blender 4.5 LTS, headless; any working directory).
# The FBX goes straight into unity/Assets/Art/Models/<Asset>/ (the only copy of the model).
# Preview renders + the triangle report go to art/previews/<asset>/ (outside Unity).
# Import settings (Bake Axis Conversion, no animation) are applied on first import by
# unity/Assets/Editor/ArtModelImportDefaults.cs.
blender -b --factory-startup --python art/blender/build_battery.py
blender -b --factory-startup --python art/blender/build_clamp.py -- --color red   # and --color black
blender -b --factory-startup --python art/blender/compose_preview.py              # fit check, reads the FBX files in Unity

# Backend (once /backend exists)
dotnet test backend/
docker compose -f backend/docker-compose.yml up   # API + Postgres
```

## How we work (rules for Claude)
- **Spec-driven:** content spec → procedure data → small tickets → implement → tests → maintainer review. Each ticket must fit in one session.
- **Tests first for pure logic** (procedure engine, electrical model, backend). Never claim something works without running the tests or a build.
- **Ask before** adding a package or paid service, changing architecture, or doing anything that costs money. Record significant decisions as short ADRs in `docs/adr/` (context, decision, consequences). Use `docs/adr/0000-template.md`.
- **Devlog:** at the end of every session, append to `docs/devlog.md`: what was done, what AI did well, where it failed, time spent.
- **Unity tooling:** use the Unity MCP server / official Claude Code plugin for live editor work. Scenes and prefabs are YAML, so prefer editor tools to hand-editing them.
- Briefly explain non-obvious technical choices.
- **Every week ends with a playable build** and a devlog entry. When time runs short, cut scope to keep each weekly build playable. There are no delivery deadlines ([BRD §1](docs/brd.md#1-business-goal-)).
- UX principles are the bar for every feature: diegetic first, one clear next action, the same verbs on every platform, + / − symbols as well as colour.

## Product decisions (traceability)
Every product artifact (content spec, storyboard, UI/UX, scope, art & audio, analytics) is traced in [docs/product-decision-log.md](docs/product-decision-log.md). Code, architecture and tooling decisions are not product decisions: they go to ADRs.
- **What gets logged:** the first iteration of any product artifact (e.g. the first UI mockups), and every substantial decision from a review (e.g. "add a highlight in step S05"). Skip small tweaks (e.g. "move this button left").
- **Review mode:** when the maintainer reviews an artifact, their chat notes are the input. Turn the notes into draft log entries (ID, date, target, title, description of ≤ 3 sentences and ≤ 250 characters, shorter is better).
- **Confirm first, then log, then change.** Show the draft entries and wait for the maintainer's OK. Only after the entries are written to the log, make the changes they describe. The same applies to first-iteration entries.
- **Ask when unsure** whether a note is a decision, or which target or artifact it applies to.
- Commits that apply a decision name its ID (`PD-012`). A resolved storyboard `open_decisions` item becomes a log entry.

## Guardrails (non-negotiable)
- Original work. **No code, assets, frameworks, documents or know-how-specific material from any employer (current or past) or its clients.**
- **Never mention any employer, its projects or its clients**, or any personal or career details of the maintainer, in the repo, README, devlog or case study.
- **No secrets in the repo.** Photon App ID, API keys and the admin password come from env/config files excluded by `.gitignore`.
- Credit every third-party and AI-generated asset (licence + source) in `CREDITS.md`.
- Blender MCP runs arbitrary Python with no auth: localhost only, review scripts before running them, work on copies.
