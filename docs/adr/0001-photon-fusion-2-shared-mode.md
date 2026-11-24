# ADR-0001: Photon Fusion 2 (Shared Mode) for networking

- **Status:** accepted, provisional until the Week 1 cross-play spike
- **Date:** 2026-11-24

## Context
A Quest (Android) trainee and a browser (WebGL) instructor must share one room. WebGL only allows WebSockets. Unity Netcode for GameObjects with Relay over WebSockets has open WebGL issues in Unity 6. We need room-by-code joining, a cheap free tier and no dedicated server to run.

## Decision
Use Photon Fusion 2 in **Shared Mode**. The procedure object has exactly one State Authority, so every client sees the same procedure state. Rooms are joined with a short code.

## Consequences
- No server to host or pay for. Photon Cloud handles relay and matchmaking.
- Shared Mode has no authoritative host. The procedure state is authoritative only through its State Authority, and anti-cheat doesn't matter for a trainer.
- We depend on Photon's free-tier CCU limit and its WebGL support. **Verify both in Week 0/1**.
- If the WebGL ↔ Quest spike fails, the fallback is multiplayer through a native desktop build, with WebGL solo only. That would be recorded as a new ADR.
