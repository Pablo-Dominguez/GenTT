# 6. Known limitations (explicit, on purpose)

This repository publishes a research prototype. Rather than hide the gaps, this page lists
them — every item below is a fact about the code as published, not a guess.

## 6.1 What does not run out of the box

| Symptom | Cause | Workaround / fix |
| --- | --- | --- |
| `ModuleNotFoundError: gurobipy` when running `main.py` | model 0 uses Gurobi | install `gurobipy` + an academic licence, or wait for M2 (open solver) |
| `ModuleNotFoundError: custom_schedule` | the package lives in `custom_schedule/custom_schedule/`, so the repo root does not expose it | `pip install ./custom_schedule` (as in the original README), or add `custom_schedule/` to `PYTHONPATH` |
| notebooks fail on `from m001 import …` | they assume the working directory is `models/` | run them from that directory, or install the repo |
| notebooks fail on `tensorflow`, `plotly`, `loguru` | used in the notebooks but absent from `genTT-env.yml` | install them ad hoc; they are presentation dependencies, not modelling ones |
| `main.py` cannot find the instance | the XML path is hard-coded and relative (`./ETL/agh-fis-spr17.xml`) | run from the repo root |
| `genTT-env.yml` mentions a machine-specific `prefix:` | conda exports that line by default | it is ignored by `mamba env create`; removed in this release for clarity |

The test suite in `tests/` deliberately covers only the parts with no solver dependency, so
CI is green without a licence.

## 6.2 What is modelled inaccurately

| Item | Reality | Consequence |
| --- | --- | --- |
| number of instructors | **synthesised** from the total teaching load and a random stress factor in [1.05, 1.25] | results depend on a modelling assumption, not on data |
| timeslot capacity of a room | reduced to "how many one-hour blocks fit in its least obstructed day" | availability per day, week masks and session lengths are lost |
| room capacity | dropped in the ETL (`Classroom.size` is never set) | model 0 cannot respect class sizes |
| distribution constraints | **not parsed**, hence not modelled | any comparison with ITC2019 penalties is incomplete |
| student requests | parsed (`Problem.students`) but unused by model 0 | the student penalty does not exist yet |
| alternative configs | flattened as if they coexisted | harmless on the bundled instance (1 config per course), wrong in general |
| session length | every session treated as one fixed-length slot | multi-slot classes are not representable |
| soft preferences | time/room/instructor preferences not modelled | model 0 has no quality objective at all |

## 6.3 Known defects in model 0

1. **Degenerate objective.** Constraints (1) and (2) imply `Σ x = |L|`, so minimising `Σ x` is
   vacuous. See [03 §3.4](03-milp-model0.md).
2. **Trimming makes the model infeasible.** When `L ≥ K`, the section index set is trimmed to
   `⌊0.8·K⌋` but constraint (1) still sums to the untrimmed `|sections|`. On the bundled
   instance that is `804 < 1 239`: unsatisfiable by construction.
3. **Size.** `|J|·|K|·|L| = 4.6·10⁸` binaries on the bundled instance; the model cannot even be
   instantiated in reasonable memory.
4. **`execute_model` writes to the working directory** (`./cached_models/*.lp`, `*.sol`) and
   keys the cache on a model name that encodes a random uuid — so caches are effectively
   never reused across runs, and are never collected.
5. **`parse_sols_ind` relies on variable names** (`x[j,k,l]` parsed with a regex) rather than
   on the solution index structure — brittle if the naming changes.
6. **Room identifiers are inconsistent in type.** `Problem.rooms` store `int` ids (parsed with
   `int(...)`), while the rooms attached to classes (`<class><room id="…"/>`) keep the raw
   `str` from the attribute, and lose their capacity. Any join between the two must cast; the
   behaviour is pinned by `tests/test_itc2019_parser.py::test_candidate_room_ids_are_strings`
   so that fixing it is a deliberate change rather than an accident.

None of these are fixed here: fixing them is milestone M1/M2 in
[05-roadmap](05-roadmap.md), and doing so would change the historical record this repository
publishes.

## 6.4 Housekeeping changes made for this release

Deliberately minimal, so the prototype stays recognisable:

- `README.md` rewritten as a project front page (it was a scratchpad of git and conda notes).
- `custom_schedule/setup.py` declared `license='MIT'` while the repository LICENSE is
  GPL-3.0; corrected to GPL-3.0 for consistency with the licence the code is distributed
  under.
- `.gitignore` contained `*.xml`, which hid the bundled instance (it had been force-added).
  The pattern was narrowed so that data files are trackable again.
- `genTT-env.yml` no longer carries a machine-specific `prefix:` line.
- Documentation (`docs/`), the GA code draft (`drafts/ga/`), a dependency-light test suite
  (`tests/`), CI, `Makefile`, `pyproject.toml`, `CITATION.cff`, and
  `scripts/describe_instance.py` were added. No modelling code was rewritten.

## 6.5 What this repository does *not* claim

- It is not an ITC2019 submission and has never been scored by the competition's tooling.
- It does not solve the bundled real-world instance; model 0 cannot, and the genetic
  algorithm is a specification, not an implementation.
- The numbers in the docs are measurements of *this* code (instance statistics, model size),
  not timetable quality results.

---

Previous: [05 — roadmap](05-roadmap.md) · Next: [references](references.md) · Back to [README](../README.md)
