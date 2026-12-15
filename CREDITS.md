# Credits

Every third-party and AI-generated asset in this repo or its builds is listed here with its source and licence.

| Asset | Source / tool | Licence | Notes |
|---|---|---|---|
| Car battery (`unity/Assets/Art/Models/Battery/`) | Procedural, built by `art/blender/build_battery.py` (Blender 4.5 LTS, scripts written with Claude Code) | Apache-2.0 (this repo) | No AI generator or third-party mesh. The "12V" glyphs come from Blender's built-in text font (Inter, SIL OFL 1.1) |
| Jump-lead clamps, red + black (`unity/Assets/Art/Models/Clamp/`) | Procedural, built by `art/blender/build_clamp.py` | Apache-2.0 (this repo) | No AI generator or third-party mesh |
| Low-poly blue sedan (`unity/Assets/Art/Models/Sedan/`) | Procedural, built live by Claude Code through the Blender MCP (Python run in Blender 4.5 LTS) | Apache-2.0 (this repo) | MCP test asset and placeholder. No AI generator or third-party mesh. No build script in the repo yet, so it can't be rebuilt from source |
| Storyboard test image `TEST01` (`docs/storyboard/img/TEST01.png`) | AI-generated with Google Gemini (`gemini-nano-banana-3`) via the Gemini API, using `tools/storyboard/generate_images.py` | Gemini API terms apply; no third-party licence | Placeholder for storyboard beat T-A01, not used in builds. Model, prompt and token usage are in `TEST01.json`. The file carries Google's C2PA content credentials marking it as AI-generated |
| Storyboard frame previews and style key (`docs/storyboard/img/T-*.jpg`, `STYLE01.jpg`, `STYLE01-base.jpg`) | AI-generated with Google Gemini (`gemini-nano-banana-3`) via the Gemini API, using `tools/storyboard/generate_images.py` with the prompts in `docs/storyboard/prompts.json` | Gemini API terms apply; no third-party licence | Storyboard previews only, not used in builds. Low-poly style per PD-050. `STYLE01` is an edit of `STYLE01-base` and is the reference image for every frame. Each image's model, prompt, references, token usage and cost are in its `.json` sidecar. The files carry Google's C2PA content credentials marking them as AI-generated |
