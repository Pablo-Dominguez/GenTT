# 5. Roadmap: from prototype to a benchmarkable solver

Milestones are ordered by dependency, not by ambition: each one has an acceptance criterion
that can be checked, and M1–M2 are prerequisites for any claim about quality.

Legend: `[x]` done in this repository · `[ ]` open.

---

## M0 — the prototype (2023–2024) · `[x]`

What this repository already contains, unchanged from the original work:

- `[x]` ITC2019 XML parser producing a full object graph (`ETL/problem.py`).
- `[x]` ETL collapsing that graph onto the reduced modelling sets (`ETL/etl.py`).
- `[x]` domain model as an installable package (`custom_schedule/`).
- `[x]` MILP *model 0* with Gurobi, solved on toy instances (`models/m001.py`).
- `[x]` exploratory notebooks: parsing, model, solution tensor, GA scaffolding.
- `[x]` a real ITC2019 instance bundled with provenance (`ETL/agh-fis-spr17.xml`).

*Acceptance (met):* the pipeline runs on the real instance and produces the modelling
quantities documented in [02](02-data-pipeline.md); model 0 solves the notebook demo.

---

## M1 — harden the pipeline · `[ ]`

The parser is faithful but partial; the ETL takes shortcuts that make results uninterpretable.
This milestone removes them.

- `[ ]` parse `<distributions>` (all types, hard and soft) into typed objects;
- `[ ]` carry room capacity, availability and travel times through to the modelling instance;
- `[ ]` represent week masks and session lengths (no more "fixed one-hour slots");
- `[ ]` validate instances against a schema and fail loudly on unknown elements;
- `[ ]` derive the instructor set from data, or expose it as a parameter of the instance
  (today it is synthesised from a random stress factor — see [02 §2.2](02-data-pipeline.md));
- `[ ]` make the ETL deterministic by default and seed-explicit;
- `[ ]` add a round-trip test: XML → objects → XML for the toy fixtures.

*Acceptance:* `scripts/describe_instance.py` reports distribution counts; every parsed element
has a unit test; the ETL output is a documented, seeded function of the input.

---

## M2 — reproducible exact model · `[ ]`

Replace Gurobi by an open stack and fix the formulation, so that the baseline is honest.

- `[ ]` port model 0 to **PuLP + HiGHS/CBC** (no licence, runs in CI);
- `[ ]` fix constraint (1) to use the trimmed section count, or drop it (it is implied by (2));
- `[ ]` non-degenerate objective: implement the ITC2019 penalty terms;
- `[ ]` variable reduction: generate only plausible `(room, slot)` pairs per section, and
  only pairs compatible with capacity and availability;
- `[ ]` report model size and solve status per instance in a machine-readable file.

*Acceptance:* `make exact INSTANCE=...` builds and solves the toy instance with an open
solver, yields the same objective as the documented Gurobi run, and CI proves it.

---

## M3 — genetic algorithm · `[ ]`

Implement [04](04-ga-approach.md) behind the API already sketched in
[`drafts/ga/`](../drafts/ga/).

- `[ ]` `encoding.py`: domains, `Gene`, `Chromosome`, seeded initialisation (Algorithm 3);
- `[ ]` `decoder.py`: occupancy structures + repair (Algorithm 4);
- `[ ]` `fitness.py`: violation counters, penalty terms, delta evaluation (Algorithm 5);
- `[ ]` `operators.py`: tournament, three crossovers, four mutations, swap;
- `[ ]` `algorithm.py`: main loop with elitism, diversification, parametrised budget (Algorithm 6);
- `[ ]` unit tests: chromosome invariants, penalty arithmetic on hand-built timetables,
  reproducibility under a fixed seed;
- `[ ]` parity test against M2 on the toy instance (same objective value).

*Acceptance:* ≥ 95 % of runs end feasible on the toy instance; penalty matches the exact
solver's optimum there; a full run on `agh-fis-spr17` completes in minutes and reports its
penalty decomposition.

---

## M4 — matheuristic · `[ ]`

- `[ ]` implement fix-and-optimise / large-neighbourhood search (Algorithm 7) on top of M2's
  sub-model builder;
- `[ ]` neighbourhood selection heuristics: conflicting sections, high-penalty sections,
  course/subpart blocks, random restarts;
- `[ ]` accept/reject policy with a time budget per round;
- `[ ]` two-stage schedule as in Rappos et al. (2022): feasibility first, polish second.

*Acceptance:* measurable improvement over M3 alone on the same budget, and never worse than
the GA best on any instance tried.

---

## M5 — benchmark and report · `[ ]`

- `[ ]` implement the official ITC2019 scoring (weights per instance, penalty normalisation);
- `[ ]` run the full ITC2019 instance set, with per-instance seeds and time limits;
- `[ ]` compare against published best-known solutions (Müller et al., 2024);
- `[ ]` publish a table plus the raw JSON results, and a short write-up of what worked;
- `[ ]` tag a release (`v0.1.0`) with the archived results.

*Acceptance:* anyone can reproduce the table from a clean clone with one command, and every
number is traceable to a commit and a seed.

---

## Backlog (nice to have, unprioritised)

- classroom equipment / room-type constraints (already placeholders in `Classroom`);
- multi-objective view: Pareto front of (student penalty, distribution penalty);
- visualisation of a timetable as a room × time heat map and a per-course Gantt chart;
- import of curricula to make `group` violations first-class;
- `Schedule` JSON (de)serialisation so runs are diffable;
- packaging the whole thing as `gentt` on PyPI once M3 lands.
