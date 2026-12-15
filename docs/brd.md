# JumpStart: product plan (BRD)

| | |
|---|---|
| **Status** | Draft v0.1, filled in interview-style |
| **Owner** | Stas |
| **Last updated** | 2026-12-14 |
| **Related** | [Content spec](content-spec.md) · [UX flows](ux-flows.md) · [ADRs](adr/) |

> **How to read this.** One page per section, tables over prose. Each section starts with the question it answers.
> This doc says *what* we build and *why*. Detail lives elsewhere and is linked, not copied:
> learning content → content spec, screen-by-screen flows → UX flows, technical decisions → ADRs.
>
> **Order of work:** goal → overview → **storyboard → features (deduced from the storyboard) → architecture (deduced from the features)**. Assets, assumptions and risks are filled in alongside.
>
> **Section status:** ⬜ not started · 🟡 draft · ✅ agreed

---

## 1. Business goal 🟡
_What does success look like, and how will we know?_

**Goal:** Ship a public, open-source XR training showcase that a non-specialist can learn a real skill from in 15 minutes, and that shows how learning design, UX and engineering practice fit together when building with AI.

| Success metric | Target | Measured by |
|---|---|---|
| **Learning:** players remember the procedure | Any positive gain: average quiz score rises by ≥ 1 point (of 5) from pre to post, across 5 playtesters | In-app pre/post quiz → admin dashboard |
| **Usability:** players can finish on their own | ≥ 4 of 5 playtesters complete the procedure without help | Playtest observation + session outcome |
| **Reach:** a visitor can try it without friction | WebGL link playable in < 30 s on a typical laptop and broadband | Manual timing on a cold browser cache |

**Non-goals:**
- Monetisation or any commercial use.
- User accounts or personal data.
- More than one scenario.
- Fidelity beyond what teaching needs (it's not a physics or vehicle simulator).
- Delivery deadlines: it's a pet project, so pace is set by quality, not a date.

---

## 2. General overview 🟡
_What is it, who is it for, and where does it run?_

**Elevator pitch:** JumpStart teaches you to jump-start a car in about 12 minutes. A trainee does the hands-on work in VR or in the browser, while a partner plays the donor car's owner and runs an instructor console. Solo players get a scripted partner. Mistakes have visible, explained consequences, and every session ends with a debrief and a checklist to keep.

| User | Who they are | What they need from JumpStart |
|---|---|---|
| **Trainee** | A non-specialist who wants to learn the skill, in VR or in the browser. Plays with a human partner or, alone, with a scripted one. | Hands-on practice with one clear next action, safe mistakes with explanations, a debrief and a checklist to keep. |
| **Partner / instructor** | The person playing alongside the trainee as the donor car's owner, in the browser. | To see what the trainee is doing, respond to requests (start the donor engine) and run the session. |
| **Trainer (dashboard)** | A trainer-player who looks back at past sessions in the web dashboard. Enters the room codes of sessions they hosted; no accounts or passwords. | Very basic stats for their own sessions: completion, common mistakes, score per learning objective. |

**Platforms:** Meta Quest 3/3S (trainee) · WebGL in a desktop browser (trainee or partner) · web dashboard (trainer).

**In scope (v1):**
- Both platforms.
- Solo play with a scripted partner.
- A skippable tutorial, offered at every launch and from a *Play tutorial* button ([PD-011](product-decision-log.md)).
- Basic multiplayer out of the box: VR or browser trainee + browser partner in one room. That means joining a room by short code, choosing a role, shared procedure state, the trainee asking the partner to start the donor engine, voice chat between trainee and partner ([PD-015](product-decision-log.md)), and the partner seeing the trainee's progress live.
- The full procedure (safety check → connect → start → disconnect; aftercare is taught by the quiz and the real-world card), with the mistakes and consequences in the [content spec](content-spec.md).
- Debrief and real-world card.
- Anonymous session analytics, with a basic stats dashboard for trainers, looked up by room code. Analytics exist only inside a session; solo sessions get a 4-digit code too ([PD-044](product-decision-log.md)).

**Out of scope (v1):** fault injection and the full instructor console (v1.1) · LLM voice instructor · other scenarios (tyre change, AED…) · EV/hybrid specifics beyond "check the owner's manual" · rewind · hand tracking · languages other than English · user accounts.

**Parked for v1.1:** controls that start in the wrong position, a manual-gearbox car, a damaged cable, a manual with information found nowhere else, the rotten-egg smell cue ([content spec §4](content-spec.md#parked-for-v11-pd-028-pd-030), PD-028, PD-030).

---

## 3. Storyboard ⬜
_What does one session look like, beat by beat?_

| # | Beat | Player sees | Player does | Learns (LO) | Partner / instructor |
|---|---|---|---|---|---|
| 1 | | | | | |

_Sketches or greybox screenshots go in `docs/storyboard/` and are linked from the beat number._

---

## 4. Features ⬜
_What does v1 do, and what matters most? Deduced from the storyboard._

Priority: **M**ust · **S**hould · **C**ould · **W**on't (v1).

| ID | Feature | User value | Priority | Milestone | Platforms |
|---|---|---|---|---|---|
| FR01 | | | | | |

---

## 5. Architecture ⬜
_What are the big blocks and how do they talk? Deduced from the features._

**Covers in detail:** the Unity client and the backend API, since both need real architecture decisions (each recorded as an ADR).
**Light touch:** the dashboard frontend is fully AI-generated and only has to work, so it gets a box on the diagram and nothing more.

**Tech stack so far (not final):**
- **Client:** Unity 6 LTS, URP, XR Interaction Toolkit 3 + OpenXR, Input System, Photon Fusion 2 (Shared Mode).
- **Backend:** ASP.NET Core minimal API (.NET 10 LTS), EF Core, PostgreSQL, Docker.
- **Dashboard:** Blazor.
- **Hosting:** WebGL build on itch.io; API, dashboard and database on Azure. A few dollars a month is acceptable.

```mermaid
flowchart LR
  %% one diagram, boxes = deployable/runtime parts
```

| Component | Responsibility | Tech | Decision |
|---|---|---|---|
| | | | ADR-xxxx |

---

## 6. Asset list ⬜
_What has to be made, how, and to what budget?_

Source: **AI** (Meshy/Tripo + Blender pipeline) · **Proc** (procedural) · **CC0** · **TTS** · **Own**.

| ID | Asset | Type | Source | Budget (tris / tex) | Needed by | Status |
|---|---|---|---|---|---|---|
| A01 | | | | | | |

---

## 7. Assumptions ⬜
_What are we betting on without proof yet?_

| ID | Assumption | If wrong… | Validate how / by when |
|---|---|---|---|
| AS01 | | | |

---

## 8. Risks ⬜
_What could stop v1 shipping or make it miss the goal?_

Likelihood / impact: **H** / **M** / **L**.

| ID | Risk | L | I | Mitigation | Trigger to act |
|---|---|---|---|---|---|
| R01 | | | | | |

---

## Open questions
_Parked during the interview; each one is answered or moved into a section._

- **§2 → §5:** dashboard lookup by room code. Solo sessions now get a 4-digit session code too (PD-044). Short codes get reused over time, so how do we keep one trainer's sessions apart from a later room with the same code?

## Changelog
| Date | Change |
|---|---|
| 2026-12-03 | Template created |
| 2026-12-04 | §1 Business goal drafted: goal, 3 metrics (no deadline metric), non-goals |
| 2026-12-04 | Working rule changed to "cut scope to keep each weekly build playable" (CLAUDE.md) |
| 2026-12-04 | §2 General overview drafted: pitch, 2 users, both platforms + basic multiplayer in v1 |
| 2026-12-04 | §1 learning target set to ≥ +1. §2: basic multiplayer defined, fault injection → v1.1, Trainer (dashboard) added as a user |
| 2026-12-04 | Sections reordered: storyboard → features → architecture. Dashboard access by room code. Hosting on Azure. Tentative tech stack recorded |
| 2026-12-14 | §2: tutorial, voice chat, session codes for solo, parked v1.1 list (PD-011, PD-015, PD-030, PD-044) |
