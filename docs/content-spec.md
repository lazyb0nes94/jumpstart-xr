# Content spec: jump-starting a car

- **Status:** draft v0.1 (2026-11-25). **Not yet cross-checked against the sources.** Items marked ⚠️ need checking or a number from the sources.
- **Owner:** Stas · ideally reviewed by a mechanic before M5 playtests.
- **Purpose:** the single source of truth for the procedure data (ScriptableObjects), the mistake catalogue, scoring, the debrief, the quiz and the real-world card. IDs here (`LO*`, `S*`, `M*`, `F*`, `Q*`) are reused in code, analytics events and the debrief.

---

## 1. Learning objectives

| ID | Objective | Observable in the sim |
|---|---|---|
| **LO1** | **Decide if it's safe.** Don't jump a cracked, leaking, swollen or frozen battery. Both systems must be 12 V. Check the owner's manual (designated remote jump points, hybrids/EVs). Wear gloves and eye protection. | Inspects the battery before connecting; refuses a damaged/frozen battery; checks the voltage label; opens the manual; puts on PPE |
| **LO2** | **Connect correctly:** red → dead **+**, red → donor **+**, black → donor **−**, last black → **unpainted metal on the dead car, away from the battery**. Clamps never touch. | Attach order; surface tag of the final ground; clamp-contact events |
| **LO3** | **Start correctly:** start the donor first and let it run a few minutes, then try the dead car; wait between attempts. | Asks the partner to start the donor; time before the first crank attempt; gap between attempts |
| **LO4** | **Disconnect safely:** reverse order (black from ground → black from donor − → red from donor + → red from dead +). Clamps never touch. | Detach order; clamp-contact events |
| **LO5** | **Aftercare:** drive 20+ minutes; get the battery and charging system checked. | Answer to the aftercare question |

## 2. Procedure: the ideal path

Phases: safety check → connect → start → disconnect → aftercare. "Partner" means the instructor (multiplayer) or the scripted partner (solo).

### Phase A: Safety check (LO1)
| ID | Step | Done when | Notes |
|---|---|---|---|
| S01 | Put on gloves and eye protection | Both PPE items equipped | Required before any clamp is grabbed (M09 otherwise) |
| S02 | Check the cars are positioned safely: close but **not touching**, both ignitions off, parking brakes on ⚠️ | Trainee inspects the gap; scenario starts with a safe gap unless a fault sets it otherwise | ⚠️ Sources also say: transmission in Park/Neutral, lights and accessories off. **Decide:** model these as inspect-only checks, or leave them out of v1? |
| S03 | Open both hoods; find the batteries / jump points; **consult the owner's manual** | Manual opened (diegetic glovebox booklet) at least once | Fault F04 hides the jump points under a cover |
| S04 | Inspect the dead battery: no cracks, leaks, swelling, ice; both batteries labelled **12 V** | Battery inspected, voltage labels inspected | If damaged/frozen (F02), the correct action is **Refuse**, which ends the scenario as a success for LO1 |

### Phase B: Connect (LO2)
| ID | Step | Done when |
|---|---|---|
| S05 | Red clamp → **dead battery +** | Red clamp A on a `terminal+` socket of the dead car |
| S06 | Other red clamp → **donor battery +** | Red clamp B on a `terminal+` socket of the donor |
| S07 | Black clamp → **donor battery −** | Black clamp C on a `terminal−` socket of the donor |
| S08 | Last black clamp → **unpainted metal on the dead car, away from the battery** (engine block / frame / designated ground point) | Black clamp D on an `unpainted_metal` socket of the dead car |

Rules that apply throughout: free clamps must never touch each other or any metal; cables are kept away from moving parts (fan, belts).

### Phase C: Start (LO3)
| ID | Step | Done when | Notes |
|---|---|---|---|
| S09 | **Ask the partner** to start the donor engine; let it run a few minutes | Request sent; donor running ≥ *T_charge* | ⚠️ *T_charge*: sources give roughly 2–5 min. In-sim time is compressed (e.g. a visible timer and the partner saying "it's been a few minutes"). F03 (weak donor) needs longer |
| S10 | Start the dead car; if it doesn't start, **wait** before trying again | Engine starts | ⚠️ Crank length per attempt and the wait between attempts need numbers from the sources. F01 (corrosion) blocks cranking until the terminal is cleaned |

### Phase D: Disconnect (LO4), reverse order
| ID | Step |
|---|---|
| S11 | Black clamp from **ground** (dead car) |
| S12 | Black clamp from **donor −** |
| S13 | Red clamp from **donor +** |
| S14 | Red clamp from **dead +** |

Clamps never touch while they're being removed. The revived car's engine keeps running throughout.

### Phase E: Aftercare (LO5)
| ID | Step |
|---|---|
| S15 | Aftercare question (the partner asks "what now?"): **drive 20+ minutes**, and **get the battery and charging system checked** |

## 3. Mistake catalogue

Each mistake has a visible in-sim consequence, a short "why" card (the real-world explanation), the objective it affects and a severity. **Severity** drives scoring and Check-mode behaviour:
- **Critical:** real risk of injury or serious damage. In Check mode the step fails. In Learn/Practice, play pauses on the why-card, then the trainee recovers.
- **Major:** damage or a failed jump is likely.
- **Minor:** poor practice with low immediate risk.

| ID | Mistake | Detected when | In-sim consequence | Why card (real world) | LO | Severity |
|---|---|---|---|---|---|---|
| M01 | **Reversed polarity** | Any red clamp on `terminal−`, or a black clamp on `terminal+` | Spark plus a blown-fuse warning; the dashboard flickers | Reversed polarity can blow fuses and damage electronics such as the ECU, alternator and battery | LO2 | Critical |
| M02 | **Clamps touching** | Two clamps of opposite polarity meet while any clamp is attached | A big spark and a hiss; the clamp glows; the partner shouts | This short-circuits the battery: large currents, heat, molten metal, possible burns or a battery explosion | LO2 / LO4 | Critical |
| M03 | **Last clamp on the dead battery's −** | Clamp D on the dead car's `terminal−` | A small spark at the terminal; a hydrogen-hazard callout | Batteries give off hydrogen gas. The final connection sparks, so it must be made away from the battery | LO2 | Major ⚠️ |
| M04 | **Bad ground**: painted metal, fuel line or moving part | Clamp D on a `painted`, `fuel_line` or `moving_part` socket | Painted: no circuit, so the car won't crank. Fuel line: severe warning. Moving part: the clamp is ripped off when the engine starts | Paint insulates. A spark near fuel is a fire risk. Moving parts can throw the cable | LO2 | Painted: Minor · Fuel line / moving part: Critical |
| M05 | **Cars touching** | Body contact flag set by the scenario or by moving a car | Warning when inspected; a stray spark at the contact point | Bodies touching create an unintended ground path and can arc | LO1 | Major |
| M06 | **Starting before all clamps are attached** | Crank/start requested while the circuit is incomplete | Click, no crank; the partner comments | No circuit means no help. Finishing the connections while an engine runs raises the spark risk | LO3 | Minor |
| M07 | **Jumping a damaged/frozen battery** | Any clamp attached when F02 is active | Hiss; the battery case bulges; a stop prompt | A cracked or frozen battery can leak acid or explode when current is forced through it | LO1 | Critical |
| M08 | **Wrong disconnect order** | Detach order ≠ S11→S14 | Spark at the terminal if a red clamp is removed while black is still on | Removing the ground first keeps the last disconnection away from the battery and avoids shorts | LO4 | Major |
| M09 | **Skipping gloves/eye protection** | A clamp is grabbed without PPE equipped | The partner reminds; a vignette flash | Battery acid and sparks are a real eye and skin hazard | LO1 | Minor ⚠️ |

⚠️ M03 severity: some sources treat it as acceptable on older cars. Decide after the source check.
⚠️ Also consider: cranking for too long or without waiting (LO3, Minor), and cable near the fan or belts (LO2, Major). Add them only if the sources support it.

## 4. Instructor fault injection

| ID | Fault | Set-up | Correct handling | Teaches |
|---|---|---|---|---|
| F01 | **Corroded terminal** | Dead + terminal has a corrosion decal; contact resistance is high | No crank until the trainee **cleans** the terminal (wire brush action), then reconnects | LO2 / troubleshooting |
| F02 | **Cracked or frozen battery** | Visible crack / ice / swelling on inspection | **Refuse** to jump; suggest a tow or replacement. Proceeding is M07 | LO1 |
| F03 | **Weak donor** | Donor charge is low | The trainee must let the donor run **longer** before cranking (S09 timer extended) | LO3 |
| F04 | **Remote jump points under a cover** | The dead car's battery is not reachable; jump posts are under a cover | Trainee checks the **manual**, finds and opens the cover, uses the posts | LO1 / LO2 |

The instructor console can enable faults before the session or, for F01 and F03, during it. In solo play the scripted partner picks from a preset scenario list.

## 5. Scoring (proposal)

- Each LO starts at 100. Deductions: Critical −50, Major −25, Minor −10. The floor is 0.
- A correct **refusal** under F02 scores LO1 = 100. LO2–LO4 are marked "not applicable" for that run.
- Learn mode isn't scored (the debrief still lists mistakes). Practice is scored with a "hints used" count. Check mode is scored with no hints.
- The debrief shows each LO score, every mistake (time · what happened · why · LO) and the ideal path next to the trainee's path.

## 6. Pre/post quiz (5 questions, one per LO)

| ID | Question | Answer | LO |
|---|---|---|---|
| Q1 | You open the hood and the dead battery's case is cracked. What do you do? | Don't jump it; call for help or replace it | LO1 |
| Q2 | Put the four connections in order. | Red→dead +, red→donor +, black→donor −, black→unpainted metal on the dead car | LO2 |
| Q3 | Where does the last black clamp go, and why? | Unpainted metal on the dead car, away from the battery, so the final spark happens away from battery gas | LO2 |
| Q4 | Which car do you start first? | The donor; let it run a few minutes, then try the dead car | LO3 |
| Q5 | Which clamp do you remove first when disconnecting? | The black one on the ground point (reverse order) | LO4 |

⚠️ LO5 isn't in the 5-question quiz. Either swap one question for an aftercare question or rely on S15. Decide when designing the UX flows.

## 7. Real-world card (one page, phone-friendly)

> **Jump-starting a car: the short version**
> _Always follow your car's owner's manual first. Hybrid or EV? Check the manual._
> 1. **Check:** gloves + eye protection · battery not cracked, leaking, swollen or frozen · both 12 V · cars not touching · both engines off
> 2. **Connect:** 🔴 dead **+** → 🔴 donor **+** → ⚫ donor **−** → ⚫ **unpainted metal** on the dead car, away from the battery
> 3. **Start:** donor first, let it run a few minutes → start the dead car → wait between tries
> 4. **Disconnect in reverse:** ⚫ metal → ⚫ donor − → 🔴 donor + → 🔴 dead +. **Never let the clamps touch.**
> 5. **After:** drive 20+ minutes · get the battery and charging system checked

The card uses + / − symbols as well as colour. Linked by QR code from the debrief.

## 8. Sources and disclaimer

**In-app disclaimer:** _"This is a training simulation. Always follow your vehicle's owner's manual."_

| Source | Cross-checked | Notes |
|---|---|---|
| [AAA Northeast](https://magazine.northeast.aaa.com/?p=27430) | ☐ | |
| [Edmunds](https://www.edmunds.com/how-to/jump-start.html) | ☐ | |
| [KBB](https://www.kbb.com/car-advice/how-to-jump-start-battery) | ☐ | |
| [Midtronics](https://www.midtronics.com/blog/whats-the-right-way-to-jump-start-a-battery/) | ☐ | |
| [Carfax](https://www.carfax.ca/learn/service/how-to-use-jumper-cables) | ☐ | |
| [Vehicle Service Pros](https://www.vehicleservicepros.com/service-repair/the-garage/blogs/blog/21238771/how-to-make-jump-starting-safe-and-effective) | ☐ | |

Cross-check task (M0): for each ⚠️ above, record what each source says, settle conflicts, and write down any rule the sources add that's missing here.
