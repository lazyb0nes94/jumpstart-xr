# Content spec: jump-starting a car

- **Status:** draft v0.3 (2026-12-05). Cross-checked against the sources ([§8](#8-sources-and-disclaimer)); decisions recorded in [§9](#9-decision-log).
- **Owner:** Stas · ideally reviewed by a mechanic before M5 playtests.
- **Purpose:** the single source of truth for *what* the trainee learns: learning objectives, the ideal procedure, the mistake catalogue, instructor faults, scoring rules, the quiz and the real-world card. It says nothing about *how* any of it is built. IDs (`LO*`, `S*`, `M*`, `F*`, `Q*`) are stable, so other documents and the debrief can refer to them.

---

## 1. Learning objectives

| ID | Objective | Observable in the sim |
|---|---|---|
| **LO1** | **Decide if it's safe.** Wear gloves and eye protection; remove metal jewellery. Secure both cars. Check the cables. Don't jump a cracked, leaking, swollen or frozen battery, or one that smells of rotten eggs. Both systems must be 12 V. Check the owner's manual (designated remote jump points, hybrids/EVs). | Puts on PPE and removes jewellery; checks both cars; inspects the cables; inspects the battery before connecting; refuses a damaged/frozen battery; checks the voltage labels; opens the manual |
| **LO2** | **Connect correctly:** red → dead **+**, red → donor **+**, black → donor **−**, last black → **unpainted metal on the dead car, away from the battery**. Clamps never touch. Cables stay clear of the fan and belts. | Order of the connections; where the last black clamp goes; whether clamps touch; where the cables lie |
| **LO3** | **Start correctly:** start the donor first and let it run 3–5 minutes, then try the dead car. Crank for no more than 5 seconds, wait at least 2 minutes between attempts, and stop after 3 failed attempts. | Asks the partner to start the donor; how long the donor runs before the first attempt; crank length; gap between attempts; number of attempts |
| **LO4** | **Disconnect safely:** let both cars run connected for a few minutes, then remove the clamps in reverse order (black from ground → black from donor − → red from donor + → red from dead +) with the revived engine running. Clamps never touch. | Order of the disconnections; whether clamps touch |
| **LO5** | **Aftercare:** drive 20–30 minutes (not idling), then get the battery and charging system tested. | Not practised in the sim. Measured by quiz question Q5 and taught on the real-world card |

## 2. Procedure: the ideal path

Phases: safety check → connect → start → disconnect. Aftercare (LO5) is covered by the quiz and the real-world card, not by a sim step. "Partner" means the instructor (multiplayer) or the scripted partner (solo).

### Phase A: Safety check (LO1)
| ID | Step | Done when | Notes |
|---|---|---|---|
| S01 | Put on gloves and eye protection; take off metal jewellery (rings, watch) | PPE is worn and jewellery is off | Required before any clamp is picked up (M09 otherwise) |
| S02 | Secure both cars: close but **not touching**, ignitions off, parking brakes on, transmission in **Park** (automatic) or **Neutral** (manual) | The trainee has checked the gap and both cars' controls | Turning off lights and accessories in the dead car is good practice: shown as a tip, never penalised |
| S03 | Inspect the jumper cables: no fraying, cuts or corroded clamps | The cables have been inspected | |
| S04 | Open both hoods; find the batteries / jump points; **consult the owner's manual** | The manual (a booklet in the glovebox) has been opened at least once | Fault F04 hides the jump points under a cover |
| S05 | Inspect the dead battery: no cracks, leaks, swelling, ice or **rotten-egg smell**; both batteries labelled **12 V** | The battery and both voltage labels have been inspected | If damaged/frozen (F02), the correct action is **Refuse**, which ends the scenario as a success for LO1 |

### Phase B: Connect (LO2)
| ID | Step | Done when |
|---|---|---|
| S06 | Red clamp → **dead battery +** | A red clamp is on the dead battery's + terminal |
| S07 | Other red clamp → **donor battery +** | The other red clamp is on the donor battery's + terminal |
| S08 | Black clamp → **donor battery −** | A black clamp is on the donor battery's − terminal |
| S09 | Last black clamp → **unpainted metal on the dead car, away from the battery** (engine block / frame / designated ground point) | The last black clamp is on unpainted metal on the dead car |

Rules that apply throughout: free clamps must never touch each other or any metal (M02); cables are kept clear of the fan and belts (M13).

### Phase C: Start (LO3)
| ID | Step | Done when | Notes |
|---|---|---|---|
| S10 | **Ask the partner** to start the donor engine; let it run **3–5 minutes** | The partner has been asked; the donor has run for at least 2 minutes of sim time | Time in the sim is compressed (e.g. a visible timer and the partner saying "it's been a few minutes"). F03 (weak donor) needs another 5 minutes |
| S11 | Start the dead car: crank for **no more than 5 s**; if it doesn't start, **wait at least 2 minutes** before trying again; **stop after 3 failed attempts** | The engine starts, or the trainee stops after 3 attempts and troubleshoots | F01 (corrosion) prevents cranking until the terminal is cleaned. Cranking too long or too soon is M12 |
| S12 | Let both cars run, still connected, for a few minutes | Both engines have run connected for the set time (compressed) | |

### Phase D: Disconnect (LO4), reverse order
| ID | Step |
|---|---|
| S13 | Black clamp from **ground** (dead car) |
| S14 | Black clamp from **donor −** |
| S15 | Red clamp from **donor +** |
| S16 | Red clamp from **dead +** |

Clamps never touch while they're being removed. The revived car's engine keeps running throughout.

## 3. Mistake catalogue

Each mistake has **exactly one** visible in-sim consequence, **one** short "why" card (the real-world explanation), the objective it affects and **exactly one** severity. If a mistake would need two consequences or two severities, it is split into separate mistakes.

**Severity** drives scoring and Check-mode behaviour:
- **Critical:** real risk of injury or serious damage. In Check mode the step fails. In Learn/Practice, play pauses on the why-card, then the trainee recovers.
- **Major:** damage or a failed jump is likely.
- **Minor:** poor practice with low immediate risk.

| ID | Mistake | Detected when | In-sim consequence | Why card (real world) | LO | Severity |
|---|---|---|---|---|---|---|
| M01 | **Reversed polarity** | A red clamp goes on a − terminal, or a black clamp on a + terminal | Spark plus a blown-fuse warning; the dashboard flickers | Reversed polarity can blow fuses and damage electronics such as the ECU, alternator and battery | LO2 | Critical |
| M02 | **Clamps touching** | Two clamps of opposite polarity meet while any clamp is attached | A big spark and a hiss; the clamp glows; the partner shouts | This short-circuits the battery: large currents, heat, molten metal, possible burns or a battery explosion | LO2 / LO4 | Critical |
| M03 | **Last clamp on the dead battery's −** | The last black clamp goes on the dead battery's − terminal | A small spark at the terminal; a hydrogen-hazard callout | Batteries give off hydrogen gas. The final connection sparks, so it must be made away from the battery | LO2 | Major |
| M04 | **Ground on painted metal** | The last black clamp goes on a painted surface | No circuit: the dead car won't crank | Paint insulates, so the circuit isn't completed | LO2 | Major |
| M05 | **Cars touching** | The cars' bodies are touching when the circuit is completed (set up by the scenario) | A stray spark at the contact point | Bodies touching create an unintended ground path and can arc | LO1 | Major |
| M06 | **Starting before all clamps are attached** | The trainee tries to start the dead car before all four clamps are attached | Click, no crank; the partner comments | No circuit means no help. Finishing the connections while an engine runs raises the spark risk | LO3 | Minor |
| M07 | **Jumping a damaged/frozen battery** | Any clamp is attached while F02 is active | Hiss; the battery case bulges; a stop prompt | A cracked or frozen battery can leak acid or explode when current is forced through it | LO1 | Critical |
| M08 | **Wrong disconnect order** | Clamps are removed in any order other than S13 → S16 | Spark at the terminal if a red clamp is removed while a black one is still on | Removing the ground first keeps the last disconnection away from the battery and avoids shorts | LO4 | Major |
| M09 | **Not prepared: no PPE, or jewellery still on** | A clamp is picked up without gloves and eye protection on, or with jewellery still on | The partner reminds; a brief flash at the edge of the view | Battery acid and sparks are a real eye and skin hazard, and metal jewellery can short a terminal and burn | LO1 | Minor |
| M10 | **Ground on a fuel line** | The last black clamp goes on a fuel line | A fire-hazard warning; the partner stops the trainee | A spark near fuel is a fire risk | LO2 | Critical |
| M11 | **Ground on a moving part** | The last black clamp goes on a moving part (fan, belt, pulley) | The clamp is ripped off when the engine starts | Moving parts can catch and throw the cable | LO2 | Critical |
| M12 | **Cranking too long or too soon** | A crank lasts longer than 5 s, or a new attempt starts less than 2 minutes after the last | A starter-overheating warning | Long cranking overheats the starter; waiting lets the donor put charge back into the dead battery | LO3 | Minor |
| M13 | **Cable near the fan or belts** | A cable lies in the path of the fan or belts while an engine is running | The cable snags and is tugged; the partner shouts | Fans and belts can catch a cable, damage it and pull clamps loose | LO2 | Major |

**PPE in other why-cards:** when a spark or acid event (M01, M02, M03, M05, M07, M08) happens while M09 is active, its why-card also points out the missing PPE.

## 4. Instructor fault injection

_Fault injection ships in v1.1 ([BRD §2](brd.md#2-general-overview-)). It is specified here so the content is ready._

| ID | Fault | Set-up | Correct handling | Teaches |
|---|---|---|---|---|
| F01 | **Corroded terminal** | The dead battery's + terminal is visibly corroded and makes poor contact | No crank until the trainee **cleans** the terminal with a wire brush, then reconnects | LO2 / troubleshooting |
| F02 | **Cracked or frozen battery** | Visible crack / ice / swelling on inspection | **Refuse** to jump; suggest a tow or replacement. Proceeding is M07 | LO1 |
| F03 | **Weak donor** | The donor battery is low | If the dead car cranks slowly, let the donor run **another 5 minutes** before the next attempt | LO3 |
| F04 | **Remote jump points under a cover** | The dead car's battery is not reachable; jump posts are under a cover | Trainee checks the **manual**, finds and opens the cover, uses the posts | LO1 / LO2 |

### Choosing faults
- **Manual:** the instructor enables faults before the session or, for F01 and F03, during it.
- **Random:** in **Practice** and **Check** mode, the instructor can switch fault selection to *Random* instead of picking faults.
  - The sim draws **0 or 1** fault at session start. "No fault" is a possible draw, so the trainee can't assume there is always a trap.
  - The **instructor sees** which fault was drawn; the **trainee doesn't**.
  - Mid-session faults (F01, F03) trigger at a random point in their phase.
- **Solo:** in Learn mode the scripted partner picks from a preset scenario list. In Practice and Check it draws faults at random, using the same rules.

## 5. Scoring (proposal)

- Each LO starts at 100. Deductions: Critical −50, Major −25, Minor −10. The floor is 0.
- A correct **refusal** under F02 scores LO1 = 100. LO2–LO4 are marked "not applicable" for that run.
- LO5 isn't scored in the sim. The debrief shows the post-quiz answer to Q5 instead.
- Learn mode isn't scored (the debrief still lists mistakes). Practice is scored with a "hints used" count. Check mode is scored with no hints.
- The debrief shows each LO score, every mistake (time · what happened · why · LO) and the ideal path next to the trainee's path.

## 6. Pre/post quiz (5 questions, one per LO)

The same 5 questions are asked before the session (pre-quiz) and after it (post-quiz). Together they measure learning gain, and the post-quiz is the only measure of LO5.

- **Pre-quiz: optional.**
  - Every question offers a **"Skip (I don't know)"** option. A skipped question counts as **incorrect**.
  - The trainee can skip the whole pre-quiz. Before they confirm, they are told: _"Skipping counts as 0 — as if every answer were wrong."_ It is then scored as 0 / 5.
- **Post-quiz: required.** It ends every session and has no skip option.

| ID | Question | Answer | LO |
|---|---|---|---|
| Q1 | You open the hood and the dead battery's case is cracked. What do you do? | Don't jump it; call for help or replace it | LO1 |
| Q2 | Put the four connections in order. | Red→dead +, red→donor +, black→donor −, black→unpainted metal on the dead car, away from the battery | LO2 |
| Q3 | Which car do you start first? | The donor; let it run 3–5 minutes, then try the dead car | LO3 |
| Q4 | Which clamp do you remove first when disconnecting? | The black one on the ground point (reverse order) | LO4 |
| Q5 | The car started and the cables are off. What should you do now? | Drive for 20–30 minutes (not idling), then get the battery and charging system tested | LO5 |

## 7. Real-world card (one page, phone-friendly)

> **Jump-starting a car: the short version**
> _Always follow your car's owner's manual first. Hybrid or EV? Check the manual._
> 1. **Check:** gloves + eye protection, jewellery off · cars not touching, engines off, parking brakes on, in Park/Neutral · cables not frayed · battery not cracked, leaking, swollen, frozen or smelling of rotten eggs · both 12 V · don't lean over the battery, no smoking
> 2. **Connect:** 🔴 dead **+** → 🔴 donor **+** → ⚫ donor **−** → ⚫ **unpainted metal** on the dead car, away from the battery. Keep cables clear of the fan and belts
> 3. **Start:** donor first, let it run 3–5 min → crank the dead car for max 5 s → wait 2 min between tries, stop after 3
> 4. **Disconnect in reverse**, engine running: ⚫ metal → ⚫ donor − → 🔴 donor + → 🔴 dead +. **Never let the clamps touch.**
> 5. **After:** drive 20–30 min (not idling) · get the battery and charging system tested

The card uses + / − symbols as well as colour. Linked by QR code from the debrief.

## 8. Sources and disclaimer

**In-app disclaimer:** _"This is a training simulation. Always follow your vehicle's owner's manual."_

Cross-checked on 2026-12-05. Four of the six original sources refused automated access (HTTP 403), so three substitutes were added. What each source says per topic is summarised in [§9](#9-decision-log).

| Source | Cross-checked | Notes |
|---|---|---|
| [Midtronics](https://www.midtronics.com/blog/whats-the-right-way-to-jump-start-a-battery/) | ☑ | Same connect order; last clamp on unpainted metal, never the dead −; drive 20–30 min, then test |
| [Vehicle Service Pros](https://www.vehicleservicepros.com/service-repair/the-garage/blogs/blog/21238771/how-to-make-jump-starting-safe-and-effective) | ☑ | About portable jump packs, not car-to-car; used only for grounding rules and crank/wait times |
| [RAC](https://www.rac.co.uk/drive/advice/how-to/how-to-jump-start-a-car/) _(substitute)_ | ☑ | Full prep list, timings, keep clear of fan/belts. Differs: switch both engines off before disconnecting |
| [AAA](https://www.aaa.com/autorepair/articles/how-to-jump-a-battery-and-get-yourself-back-on-the-road) _(substitute)_ | ☑ | Closest match to this spec; timings, PPE "not optional", drive 20–30 min, battery test |
| [Interstate Batteries](https://www.interstatebatteries.com/en-ca/blog/official-way-to-jumpstart-a-battery) _(substitute)_ | ☑ | PPE + remove jewellery; slightly different clamp order; driving alone won't fully recharge |
| [AAA Northeast](https://magazine.northeast.aaa.com/?p=27430) | ☒ | 403, not read |
| [Edmunds](https://www.edmunds.com/how-to/jump-start.html) | ☒ | 403, not read |
| [KBB](https://www.kbb.com/car-advice/how-to-jump-start-battery) | ☒ | 403, not read |
| [Carfax](https://www.carfax.ca/learn/service/how-to-use-jumper-cables) | ☒ | 403, not read |

The 403 pages can still be read by hand in a browser if a fourth opinion is needed.

## 9. Decision log

_Decisions taken by the owner on 2026-12-05 after the source cross-check. New open questions go in a "Decisions needed" list above this log._

_This log is closed. From 2026-12-11, new content decisions go to the [product decision log](product-decision-log.md) (PD-002 is this spec's baseline)._

| ID | Topic | Decision | Basis |
|---|---|---|---|
| D1 | Car preparation (S01–S03) | Required: cars not touching, ignitions off, parking brake + Park/Neutral, cable check, jewellery off. Lights/accessories off is a tip with no penalty | Not touching + ignitions off: all sources. Brake + P/N: AAA, RAC. Cable check: AAA, RAC, VSP. Jewellery: AAA, RAC, Interstate, VSP. Lights: RAC only |
| D2 | Donor run time (S10) | Teach 3–5 min; the sim accepts ≥ 2 min of compressed time; F03 adds 5 min | AAA 3–5 min · RAC up to 5 min · AAA: 5 more min if it cranks slowly |
| D3 | Cranking (S11) | Crank ≤ 5 s, wait ≥ 2 min, stop after 3 attempts | RAC ≤ 5 s, VSP ≤ 3 s; RAC/VSP wait 2–3 min; AAA stop after the third try |
| D4 | M03 severity | Major. The "acceptable on older cars" note was dropped | Every source says don't; none supports an older-car exception |
| D5 | M09 severity | Minor; later spark/acid why-cards mention missing PPE | AAA: eye protection "not optional"; Interstate, VSP: PPE; RAC, Midtronics: silent |
| D6 | New mistakes | Added M12 (cranking too long / too soon, Minor) and M13 (cable near fan/belts, Major) | Both supported by AAA, RAC, VSP |
| D7 | M04 severity | Major (a failed jump matches the definition) | All sources: ground must be unpainted |
| D8 | M05 consequence | A stray spark at the contact point | Design choice |
| D9 | Quiz | Pre-quiz optional: each question has "Skip (I don't know)" = incorrect; skipping the whole pre-quiz scores 0 / 5, and the trainee is told so first. Post-quiz required, no skip | Design choice: LO5 is measured only by the post-quiz; a skipped pre-quiz still gives a baseline for learning gain |
| D10 | Quiz size | 5 questions, one per LO. "Why does the last clamp go away from the battery?" was dropped; M03's why-card and the real-world card teach it | Design choice |
| D11 | Random faults: count | 0 or 1 per session; "no fault" can be drawn | Design choice |
| D12 | Random faults: visibility | Instructor sees the drawn fault; trainee doesn't | Design choice |
| D13 | Random faults: timing, solo | Drawn at session start; mid-session faults trigger at a random point in their phase; also used in solo Practice/Check | Design choice |
| D14 | Disconnect (S12–S16) | Revived engine keeps running; new S12 "let both run connected" before disconnecting | Keep running: AAA, Midtronics (RAC differs). Run connected first: AAA, Midtronics |
| D15 | Aftercare wording | "Drive 20–30 minutes (not idling), then get the battery and charging system tested" | Midtronics, AAA, RAC; testing: Midtronics, AAA, Interstate |
| D16 | Extra safety tips | Rotten-egg smell is an S05 inspect cue; "don't lean over the battery, no smoking" is on the real-world card; other tips are out of v1 | AAA, Interstate (smell); RAC (leaning, smoking) |
| D17 | Skipped safety checks (S02–S05) | No mistake for skipping a check: the sim can't reliably tell whether a trainee checked something. Trainees learn the value of checking when they occasionally miss a fault such as a broken battery (F02) and see the consequence | Design choice |
