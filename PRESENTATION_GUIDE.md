# ROSTERGUARD — recommended MIS presentation structure

The assignment brief asks for a solution proposal applying MIS concepts and a technology-enabled prototype. It does **not** prescribe a slide count or presentation duration. This is a recommended 10–12 slide structure, not a faculty-mandated format.

1. **Title & team** — ROSTERGUARD, team names/roll numbers, IIM Kashipur, MIS course.
2. **Organization & context** — IndiGo as case organization; explain airline network interdependence.
3. **Problem evidence** — DGCA inquiry summary: over-optimisation, inadequate buffers, software-support and operational-control deficiencies. Cite the official PIB source.
4. **Problem statement & scope** — crew availability → duty-block coverage → possible flight exposure; explicitly exclude full airline operations.
5. **Proposed solution** — ROSTERGUARD workflow and what decision it supports.
6. **MIS architecture & data model** — Crew, DutyBlock, Flight, Scenario tables; show primary/foreign-key relationships.
7. **MIS frameworks** — MOT, DSS, process modelling, value chain, value web, IT strategy alignment; Porter's Five Forces as strategic context.
8. **Live prototype demonstration** — baseline, crew unavailability, reserve capacity 0/1/2, compare results and saved history.
9. **People & process changes** — planners, operations control, IT/data owners, human approval and escalation.
10. **Evaluation: benefits & challenges** — possible visibility/coordination benefits vs data quality, integration, privacy, model validation and adoption risks.
11. **Limitations & future scope** — synthetic data, simplified assumptions, missing operational/legal constraints.
12. **Conclusion & references** — key insight, official references, prototype link/QR code.

## Suggested live demo (2–3 minutes)
- Open dashboard and identify the synthetic baseline.
- Run a baseline with no unavailable crew.
- Mark both Delhi captains unavailable and set reserve rank to 1; run and inspect uncovered duty block(s).
- Repeat with reserve rank 2; compare recovery and reserve deployment.
- Open Scenario History and download the Excel database.
- State clearly that this is a synthetic academic decision-support model, not an IndiGo system or legal crew-rostering engine.

## Questions to prepare for
- Why is this an MIS/DSS rather than just a dashboard?
- What are the entities, primary keys and foreign keys?
- What data is required in a real airline deployment?
- How does the model decide a reserve is eligible?
- Why are duty/rest thresholds illustrative?
- What is the utilisation-versus-resilience trade-off?
- Who makes the final decision?
- What are the limitations and risks of using synthetic data?
