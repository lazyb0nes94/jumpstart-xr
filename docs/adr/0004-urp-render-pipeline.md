# ADR-0004: Universal Render Pipeline (URP) for Quest and WebGL

- **Status:** accepted
- **Date:** 2026-11-25

## Context
One Unity project must render on two constrained targets:
- **Meta Quest 3/3S:** standalone Android with a mobile GPU (Snapdragon XR2 Gen 2). It has to hold a stable **72 fps in stereo**.
- **WebGL in the browser:** WebGL 2 with a tight GPU and memory budget, on unknown hardware.

The scene is small (two cars in a parking lot at night) and the art is AI-generated glTF with standard PBR materials. We want one set of scenes, materials and code for both targets.

Options considered:

| Pipeline | Quest | WebGL | Notes |
|---|---|---|---|
| **URP** | Fully supported. Single-pass instanced stereo, foveated rendering via OpenXR, motion vectors for Application SpaceWarp | WebGL 2 supported; WebGPU on the way | Unity's default for XR templates; Meta's Unity samples target it |
| **Built-in (BiRP)** | Works | Works | Being phased out by Unity in favour of URP; new XR features land in URP first |
| **HDRP** | **Not supported** on Android/Quest | **Not supported** | High-end PC and console only |
| **Custom SRP** | Full control | Full control | Engineering cost far beyond a solo, 12 h/week project |

## Decision
Use **URP**, with **one pipeline asset per platform**, selected through quality levels:
- **Quest:** forward rendering, MSAA 4x, HDR off, minimal or no post-processing, single-pass instanced, foveated rendering on, mostly baked lighting with few real-time lights.
- **WebGL:** forward rendering, MSAA or FXAA as performance allows, light post-processing at most, lower shadow and texture settings.

Scenes, materials (URP Lit / Shader Graph) and code stay shared. Only the rendering budget differs per platform.

## Consequences
- **Easier:** one pipeline across targets; the best-supported path for XRI 3, OpenXR and Meta tooling; Shader Graph for small effects (sparks, glow, warning highlights); glTF PBR assets map straight to URP Lit.
- **Harder:** the defaults are too heavy for Quest, so a performance pass is needed (part of M2). Built-in-era shaders and materials need converting. Custom render passes would mean learning Unity 6's Render Graph API. We avoid them unless a feature really needs one.
- **Revisit:** if WebGPU becomes the stable default web target in a later Unity LTS, check whether to move the web build to it (in a new ADR). Performance budgets (Quest: < ~500k triangles, ~100 draw calls) are checked in the M2 performance pass.
