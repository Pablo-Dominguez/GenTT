# GenTT — Genetic algorithms for the university course timetabling problem

[![CI](https://github.com/Pablo-Dominguez/GenTT/actions/workflows/ci.yml/badge.svg)](https://github.com/Pablo-Dominguez/GenTT/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: GPL v3](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)

Research prototype and design notes for an automated timetable generator for the university
course timetabling problem (UCTP), built around the real-world instances of the
[International Timetabling Competition 2019 (ITC2019)](https://www.itc2019.org/).

> **Status: research showcase, not a solver.** This repository documents work in progress
> (2023–2024): an ITC2019 data pipeline, a mixed-integer programming model, and the design —
> pseudocode plus a code draft — of a genetic algorithm meant to scale beyond it. Nothing
> here is claimed to produce competitive timetables yet. See
> [Status](#status-what-is-done-and-what-is-not) and [docs/05-roadmap.md](docs/05-roadmap.md).

---

## Why this repository exists

University timetabling is a notoriously hard combinatorial problem: assign every class of
every course to a room and a time period so that no resource is used twice, while respecting
curricula and student choices, and while minimising soft penalties (gaps, room changes,
teacher preferences). Real instances — such as the ITC2019 set — contain hundreds of
courses, thousands of classes, dozens of rooms and tens of thousands of student requests.

The project attacks that problem in three steps:

1. **Read real data.** Parse the standardised ITC2019 XML format into typed Python objects.
2. **Model it exactly.** Write down a mixed-integer program (*model 0*) and learn where the
   formulation breaks down at real instance sizes.
3. **Scale heuristically.** Move to a genetic algorithm over the same representation, and
   later to a matheuristic in the spirit of
   [Rappos et al. (2022)](https://doi.org/10.1007/s10951-021-00715-5) — the ITC2019
   runner-up, whose approach is a two-stage MIP + local-search scheme.

Steps 1 and 2 are implemented and were exercised on a full real-world instance. Step 3
exists as an exploratory notebook and is specified here in detail as pseudocode, with a
typed code skeleton to build on. That is what this repository publishes: **the work that was
done, plus the plan for the work that was not**.

![solution tensor](data/visualizations/tensor.png)

<sub>A solved toy instance (12 instructors × 32 timeslots × 27 sections) rendered as a
sparse tensor — the natural data structure of any solution method for this problem
(`models/m001.ipynb`).</sub>

---

## Status: what is done and what is not

| Component | State | Where |
| --- | --- | --- |
| ITC2019 XML parser (rooms, courses, configs, subparts, classes, students, travel times, unavailable periods) | **implemented**, exercised on `agh-fis-spr17` | [`ETL/problem.py`](ETL/problem.py) → [docs/02](docs/02-data-pipeline.md) |
| ETL: instance → normalised `Schedule` (instructors, classrooms, timeslots, sections) | **implemented**, with documented simplifications | [`ETL/etl.py`](ETL/etl.py) |
| Domain classes (`Schedule`, `Course`, `Section`, `Instructor`, `Classroom`, `TimeSlot`) | **implemented** | [`custom_schedule/`](custom_schedule/) |
| MILP *model 0* (Gurobi) | **solved on small instances**; intractable on the real one (≈4.6·10⁸ binaries) | [`models/m001.py`](models/m001.py) → [docs/03](docs/03-milp-model0.md) |
| Genetic algorithm | **design + notebook scaffolding only** (no working fitness or loop) | [`notebooks/ga_exploration.ipynb`](notebooks/ga_exploration.ipynb) → [docs/04](docs/04-ga-approach.md) |
| GA code draft (typed skeleton, `NotImplementedError`) | **published as a starting point** | [`drafts/ga/`](drafts/ga/) |
| Matheuristic (MIP-guided local search, LNS) | **planned** | [docs/04 §4.7](docs/04-ga-approach.md) |
| Benchmarking against ITC2019 best-knowns | **planned** | [docs/05](docs/05-roadmap.md) |
| Tests for the parser and ETL (no solver licence needed) | **implemented**, run in CI | [`tests/`](tests/) |

The prototype runs end to end only with a Gurobi licence and the original scientific stack
(see [Quickstart](#quickstart)); everything else here — docs, parser, tests — is
deliberately dependency-light.

---

## The data: one real ITC2019 instance

`ETL/agh-fis-spr17.xml` (15 MB, bundled for reproducibility) is a real-world instance in the
official ITC2019 XML format. The figures below are produced by the code in this repository:

```bash
python scripts/describe_instance.py ETL/agh-fis-spr17.xml
```

| Property | Value |
| --- | --- |
| Instance | `agh-fis-spr17` (ITC2019 real-world dataset) |
| Horizon | 7 days × 288 fifteen-minute slots/day (2 016 slots per week) × 16 weeks |
| Rooms | 80 (total capacity 3 493; 68 with unavailable periods; 2 602 travel-time entries) |
| Courses / configs / subparts / classes | 340 / 340 / 665 / **1 239** |
| Students | 1 641 (13 415 student–course requests) |
| Class sizes | 1 … 240 |
| Objective weights (time / room / distribution / student) | 4 / 1 / 15 / 5 |

What the ETL derives from it — and where the trouble starts:

| Quantity | Value |
| --- | --- |
| Instructors `J` (from total credit units) | 569 |
| Timeslots `K` (from room availability) | 1 005 |
| Sections `L` (flattened classes) | 1 239 → trimmed to **804** by the prototype's overflow rule |
| Binary variables of model 0, `J × K × L` | **459 763 380** |

That last row is the whole motivation for the genetic approach: an exact model on this
formulation is out of reach, so the representation — not the objective — has to change.

---

## Repository map

```
ETL/                        ITC2019 parsing and transformation
  problem.py                  XML → Problem / Room / Course / Config / Subpart / Class / Student
  etl.py                      Problem → normalised Schedule (the modelling input)
  agh-fis-spr17.xml           real ITC2019 instance (provenance: data/README.md)
  etl.ipynb                   exploratory parsing notebook
custom_schedule/            domain model (installable: pip install ./custom_schedule)
models/                     model 0 (MILP) and its notebooks
main.py                     end-to-end prototype entry point (needs Gurobi)
notebooks/                  snapshots of the exploratory notebooks, incl. the GA design
docs/                       the research write-up: problem, pipeline, model, approach, roadmap
drafts/ga/                  code draft of the genetic algorithm (pseudocode as Python)
scripts/                    small utilities that need no solver (instance description, …)
tests/                      pytest suite for the parser and ETL
data/README.md              where the instance comes from and how to cite it
```

## Documents

| Document | Contents |
| --- | --- |
| [docs/01-the-problem.md](docs/01-the-problem.md) | UCTP as formalised by ITC2019: entities, hard and soft constraints, penalties, XML format |
| [docs/02-data-pipeline.md](docs/02-data-pipeline.md) | The XML → `Problem` → `Schedule` transformation, with pseudocode and simplifications |
| [docs/03-milp-model0.md](docs/03-milp-model0.md) | Model 0 in full: sets, parameters, variables, constraints (1)–(5), objective, size analysis, limits |
| [docs/04-ga-approach.md](docs/04-ga-approach.md) | **The proposed approach**: encoding, decoder, penalised fitness, operators, repair, matheuristic extension, pseudocode (Algorithms 3–7) |
| [docs/05-roadmap.md](docs/05-roadmap.md) | Milestones from prototype to benchmarkable solver |
| [docs/06-limitations.md](docs/06-limitations.md) | Everything that does not run today, and why — kept deliberately explicit |
| [docs/references.md](docs/references.md) | Annotated bibliography |

## Quickstart

```bash
git clone https://github.com/Pablo-Dominguez/GenTT.git
cd GenTT
python -m pip install -r requirements.txt   # numpy + pytest, nothing else
make test                                   # parser and ETL suite, no licence needed
python scripts/describe_instance.py ETL/agh-fis-spr17.xml
```

Reproducing the historical prototype (model 0) additionally needs Gurobi and the original
scientific stack; the full recipe, and its caveats, are in
[docs/06-limitations.md](docs/06-limitations.md):

```bash
mamba env create -f genTT-env.yml   # gurobipy 10.0.3, numpy, scipy — licence required
mamba activate gentt-env
pip install ./custom_schedule       # the domain model used by the ETL
python main.py                      # parse the instance, build and solve model 0
```

## CI

`.github/workflows/ci.yml` runs the test suite on Python 3.10–3.13. It deliberately covers
only what needs no solver: the ITC2019 parser and the schedule generation. Solver-dependent
notebooks are not executed in CI, because they require a Gurobi licence.

## Roadmap (summary)

- **M1 — harden the pipeline**: strict schema validation, distribution constraints, room and
  time slack, deterministic instance derivation. *(this release: baseline)*
- **M2 — open solvers**: re-express model 0 with PuLP + HiGHS/CBC, so the exact model is
  reproducible without a commercial licence.
- **M3 — genetic algorithm**: implement the design in [docs/04](docs/04-ga-approach.md)
  behind the draft API in [`drafts/ga/`](drafts/ga/), with feasibility repair.
- **M4 — matheuristic**: fix-and-optimise / large-neighbourhood search with sub-MIPs, in the
  spirit of [Rappos et al. (2022)](https://doi.org/10.1007/s10951-021-00715-5).
- **M5 — benchmark**: implement the ITC2019 scoring function and compare against published
  best-known solutions ([Müller et al., 2024](https://doi.org/10.1007/s10951-023-00801-w)).

## References (abridged)

- Rappos, E., Thiémard, E., Robert, S., Hêche, J.-F. (2022). *A mixed-integer programming
  approach for solving university course timetabling problems.* Journal of Scheduling 25,
  391–404. [doi:10.1007/s10951-021-00715-5](https://doi.org/10.1007/s10951-021-00715-5)
- Müller, T., Rudová, H., Müllerová, Z. (2024). *Real-world university course timetabling at
  the International Timetabling Competition 2019.* Journal of Scheduling 28(2), 247–267.
  [doi:10.1007/s10951-023-00801-w](https://doi.org/10.1007/s10951-023-00801-w)
- de Werra, D. (1985). *An introduction to timetabling.* European Journal of Operational
  Research 19(2), 151–162.
- Schaerf, A. (1999). *A survey of automated timetabling.* Artificial Intelligence Review 13,
  87–127.
- Lewis, R. (2008). *A survey of metaheuristic-based techniques for university timetabling
  problems.* OR Spectrum 30(1), 167–190.

The full annotated list is in [docs/references.md](docs/references.md).

## Licence, citation and provenance

- **Licence**: [GPL-3.0](LICENSE), inherited unchanged from the original repository.
- **Citation**: [CITATION.cff](CITATION.cff).
- **Provenance**: a public copy of a private research prototype developed in 2023–2024 by
  Pablo Domínguez Balbás with Jorge Balbás. The full commit history of the prototype branch
  is preserved; commit authorship was normalised to current GitHub identities, and
  co-authored commits remain attributed to their author. The bundled ITC2019 instance is
  third-party benchmark data — see [data/README.md](data/README.md).
- This baseline is meant to be grown in the open: issues and pull requests are welcome.

