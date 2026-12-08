# Week 0 setup

Exit criterion: **a Fusion sample runs in the editor.** Tick each step only after it has been checked.

## Verified facts, checked 2026-11-24
| Question | Finding | Impact |
|---|---|---|
| Unity 6 LTS | **6.3 LTS** is the current LTS. Hub offers `6000.3.29f1`. 6.0 LTS support ended Oct 2026. | Pin 6000.3.29f1 (ADR-0002). |
| Photon Fusion 2 | Fusion **2.1** for Unity is stable. Plans: 20 CCU free dev plan, and a 100 CCU free plan (Fusion/Quantum, **one app per customer**). Shared Mode is documented for WebGL. | Start on the 20 CCU dev app. Keep the 100 CCU free plan for the public launch. |
| Official Unity MCP | Needs Unity 6+ and `com.unity.ai.assistant`, plus a Unity Cloud project and **an active Unity AI trial/subscription**. Not clear whether it works on Personal. | Check the Unity AI trial terms. Fallback: a community Unity MCP server (needs approval, as it is a package). |
| Meta XR Simulator | **Apple Silicon only** ("Mac ARM" builds). No Intel support found. | **Not usable on this Intel Mac.** Use the XRI **XR Device Simulator** plus device builds. |
| GameCI + Personal | Unity dropped manual `.alf` activation for Personal. GameCI v4 actions have an updated flow. | Resolve when CI is set up (M1). Check against game.ci/docs/github/activation. |
| Photon SDK in a public repo | _Open_: check whether Photon's SDK licence allows the SDK to be committed to a public repo. | Decides whether `Assets/Photon/` is committed or git-ignored and fetched in CI. |

## Steps
- [x] **1. CLI tools:** `gh` 2.105 (Homebrew), `uv` 0.13.10 (PyPI wheel in `~/.local/share/uv-venv`, linked from `~/.local/bin`; Homebrew has no Intel bottle), Blender 4.5.17 LTS x86_64 (cask; Blender 5.x dropped Intel Macs)
- [x] **2. Unity 6000.3.29f1** (x86_64) with Android Build Support (+ SDK/NDK, OpenJDK) and Web (WebGL), installed via the Hub CLI. Editor launch is checked in step 4. Quest `adb` check deferred to M2.
- [x] **3. GitHub:** `gh auth login` → create the public repo `jumpstart-xr` → add the Apache-2.0 `LICENSE` → first commit + push
- [ ] **4. Unity project:** created 2026-12-08 with `unity projects create unity --output-dir . --editor-version 6000.3.29f1 --template com.unity.template.urp-blank --no-cloud` (Universal 3D, not linked to Unity Cloud). It also added `com.unity.pipeline` 1.0.1 and Cinemachine 3.1.8 (unasked; keep or remove), and turned on Developer Data diagnostics. _Still to do:_ product name "JumpStart", Company, Android + Web build profiles, and trimming template packages.
- [ ] **5. Core packages** (approve the list first): XR Interaction Toolkit 3, OpenXR + Meta Quest feature group, Input System (check it's active), Test Framework
- [ ] **6. Photon:** account → create a **Fusion 2** app (dev plan) → App ID kept out of git → import Fusion 2.1 SDK → **run a Fusion sample in the editor** ✅ exit criterion
- [x] **7. Unity MCP:** the official server is now built into the `unity` CLI (`unity mcp`, CLI 1.3.0). The old AI Assistant MCP is deprecated. The Editor side is the free `com.unity.pipeline` package, which works on Personal. Registered as `unity-editor` in `.mcp.json` (`unity mcp --tool-groups --project-path unity`). Smoke test 2026-12-08: handshake OK, 42 tools listed from the open Editor. The Editor must be open; the server does not start it. In Claude Code, Unity recommends `unity command …` over MCP (it reaches more).
- [x] **8. Blender MCP:** community **MCP for Blender** (`mcp-for-blender`, GPL-3.0), pinned to **2.5.0** in the project `.mcp.json`. Package reviewed before install: the add-on listens on `127.0.0.1:9876` only (checked with `lsof`); content telemetry is opt-in and off; the anonymous usage record is disabled with `DISABLE_TELEMETRY=true`. Add-on installed to Blender 4.5 user add-ons and enabled. Connection and viewport screenshot tested 2026-12-08. If a "contribute session data" dialog appears, answer **No**. The add-on runs any Python it is sent: keep Blender closed when not in use.
- [ ] **9. Meshy / Tripo accounts:** record the current free-tier licence and download limits in `CREDITS.md` notes
- [ ] **10. Docker Desktop** running (needed from M1.5; just check `docker info`)
