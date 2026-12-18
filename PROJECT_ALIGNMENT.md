# ROSTERGUARD mapped to the IIM Kashipur MIS project brief

The assignment asks for (1) a solution proposal applying MIS concepts, (2) a prototype using technology such as a spreadsheet/database, and (3) a final written report. The report should cover issues, solution, data, process changes, people issues, MIS concepts/frameworks, challenges and benefits. It specifies 7–10 pages excluding title page and references, with an abstract (maximum 200 words), index, introduction, background, proposed solution/application of IS concepts, prototype evaluation/recommendations, conclusion, references in APA style and optional appendix.

## Problem and scope
Organization: IndiGo, used as the case organization.
Problem focus: crew-roster resilience and crew availability disruption. The official public inquiry into the December 2025 disruptions identified planning, buffer, software-support and operational-control issues. This prototype is a proposed decision-support layer inferred from those public findings; the inquiry did not prescribe ROSTERGUARD.
Scope: synthetic crew master, duty blocks, flight legs, standby eligibility, simple scenario simulation and saved comparisons. Excludes actual IndiGo records, full crew pairing, validated regulatory computations and full airline operations.

## MIS concepts mapped to the prototype
- MOT (Management, Organisation, Technology): management sets resilience/utilisation policy and thresholds; operations control and crew planning coordinate decisions; technology integrates crew, duty-block and flight records.
- Data modelling: relational entities `Crew`, `DutyBlock`, `Flight`, `Scenario`, with primary and foreign keys.
- Process modelling: roster baseline → disruption input → eligibility checks → standby allocation → coverage status → manager review → scenario history.
- Decision Support System: what-if simulation compares alternative reserve/delay/rest assumptions; final operational decision remains with authorised human personnel.
- IT strategy alignment: supports resilience, coordination and visibility while making cost/utilisation trade-offs explicit.
- Value chain: crew planning and operations control support flight operations and customer service; disruption propagation can affect downstream service delivery.
- Value web: crew planning, operations control, airports/ATC, regulator and passengers are interdependent stakeholders.
- Porter's Five Forces: service reliability can influence rivalry and customer choice; this is contextual analysis, not a quantitative model built into the software.

## Prototype components
1. Dashboard: current synthetic roster snapshot and recent saved runs.
2. Scenario simulator: unavailable crew, standby rank, delay and illustrative duty/rest assumptions.
3. Scenario history: persisted what-if runs and result snapshots.
4. Data explorer: crew, duty blocks and flights.
5. Excel export: database tables, scenario history and assumptions.

## People and process changes
- People: crew planners, operations control, IT/data owners and authorised decision-makers need role clarity, training and escalation protocols.
- Process: introduce a pre-disruption resilience check and documented scenario review; human approval remains mandatory.
- Governance: real data access, privacy, audit trails, validated legal rules, integration testing and change management would be prerequisites.

## Challenges and benefits
Potential benefits to evaluate (not claimed as achieved): earlier visibility of roster exposure, structured what-if comparisons, more transparent standby trade-offs and an auditable scenario history.
Challenges: data accuracy/latency, integration with scheduling systems, privacy/security, model validity, adoption, operational complexity and regulatory validation.

## Evidence and caveats
The official DGCA inquiry summary is evidence of the business problem; it does not validate this proposed system. All prototype data is synthetic. All duty/rest thresholds are illustrative modelling assumptions and are not current legal limits. No causal claim is made that this tool would have prevented the 2025 disruptions.
