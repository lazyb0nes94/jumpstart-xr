# ADR-0002: Unity 6 LTS + URP, Personal licence

- **Status:** accepted
- **Date:** 2026-11-24

## Context
We target Meta Quest 3/3S (Android, OpenXR) and WebGL from one project. The dev machine already had Unity 6.2 (`6000.2.10f1`), which is a non-LTS release with a shorter support window. CI (GameCI) and SDKs (Fusion 2, XRI 3, Meta OpenXR) are best supported on LTS streams.

## Decision
Use the **latest Unity 6 LTS** editor (currently **6000.3.29f1**, Intel/x86_64 build), with Android and WebGL modules and URP. The exact version is pinned in `unity/ProjectSettings/ProjectVersion.txt` and in CI. Use the Unity Personal licence.

## Consequences
- The editor version is pinned and upgraded only on purpose (each upgrade gets an ADR note).
- GameCI must use the Personal-licence activation flow (verify in Week 0).
- Unity 6.2 stays installed but this project doesn't use it.
- Why URP rather than the other pipelines: see [ADR-0004](0004-urp-render-pipeline.md).
