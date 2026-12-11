# 3. Model 0 — the exact formulation (MILP)

Model 0 is the first exact formulation attempted in the project: a binary assignment model
solved with Gurobi through `gurobipy`. The implementation is
[`models/m001.py`](../models/m001.py) (79 lines, unchanged from the prototype); the notebook
[`models/m001.ipynb`](../models/m001.ipynb) documents the intent and renders the solution.

It is included here because it produced the two observations that motivated the genetic
approach: the formulation is **degenerate** (its objective carries no information) and it is
**too large** (4.6·10⁸ binaries on the real instance).

## 3.1 Sets and parameters

| Symbol | Meaning | Source in code |
| --- | --- | --- |
| `J` | instructors, indexed by `j` | `len(schedule.instructors)` |
| `K` | timeslots (room–slot pairs), indexed by `k` | `len(schedule.timeslots)` |
| `L` | sections, indexed by `l` | `len(schedule.sections)` (possibly trimmed) |
| `σ_j` | maximum teaching load of instructor `j` (9 units) | `schedule.instructors[j].max_units` |
| `λ_l` | credit units of the course of section `l` (∈ {3, 5}) | `schedule.sections[l].course.credit_units` |

## 3.2 Decision variables

```
x[j,k,l] ∈ {0,1}       1 iff section l is taught by instructor j in timeslot k
```

Implementation: `model.addVars(J, K, L, vtype=GRB.BINARY, name="x")`.

## 3.3 Constraints

The model imposes five constraint families, exactly as coded:

**(1) Total assignment.**
```
Σ_{j∈J} Σ_{k∈K} Σ_{l∈L} x[j,k,l]  =  |sections|
```

**(2) Every section is taught exactly once.**
```
Σ_{j∈J} Σ_{k∈K} x[j,k,l]  =  1        ∀ l ∈ L
```

**(3) Every timeslot hosts at most one section** (room uniqueness, since `k` is a room–slot
pair).
```
Σ_{j∈J} Σ_{l∈L} x[j,k,l]  ≤  1        ∀ k ∈ K
```

**(4) An instructor teaches at most one section per timeslot** (personal clash).
```
Σ_{l∈L} x[j,k,l]  ≤  1                ∀ j ∈ J, ∀ k ∈ K
```

**(5) Instructor teaching load.**
```
Σ_{k∈K} Σ_{l∈L} λ_l · x[j,k,l]  ≤  σ_j   ∀ j ∈ J
```

**(6) Objective.**
```
minimise   Σ_{j,k,l} x[j,k,l]
```

## 3.4 Reading the model critically

Writing it down was the point; the analysis is the result.

**The objective is degenerate.** Constraint (2) forces `Σ_k Σ_j x[j,k,l] = 1` for every
section, so `Σ x = |L|` identically on the feasible region. Minimising it is meaningless:
*every* feasible solution is "optimal", and the solver cannot distinguish a good timetable
from a terrible one. Model 0 is a pure feasibility model — a matching problem with side
constraints — not an optimisation model.

**The overflow rule makes it infeasible on the real instance.** When `L ≥ K`, `model_schedule`
replaces `L` by `⌊0.8·K⌋`:

```python
if len(l_values) >= len(k_values):
    print("Warning! More sections that slots found. Trimming sections @ 0.8")
    l_values = range(int(0.8 * len(k_values)))
```

but constraint (1) still requires `Σ x = len(schedule.sections)` — the *untrimmed* count.
With `L = 1 239` and `⌊0.8 · K⌋ = 804`, the left-hand side can reach at most 804 while the
right-hand side is 1 239: the model is infeasible by construction, which is precisely the
regime in which the rule fires. The fix is trivial (use the trimmed count on both sides, or
drop constraint (1) as redundant given (2)) and is part of milestone M1.

**It is too large.** `|J| · |K| · |L|` grows as the product of three independent dimensions:

| Instance | `J` | `K` | `L` | binaries |
| --- | --- | --- | --- | --- |
| notebook demo (`m001.ipynb`) | 12 | 32 | 27 | 10 368 |
| `agh-fis-spr17`, trimmed | 569 | 1 005 | 804 | 459 763 380 |
| `agh-fis-spr17`, untrimmed | 569 | 1 005 | 1 239 | 708 429 195 |

The demo solves because it is four orders of magnitude smaller. On the real instance, not
even *storing* the variable matrix is reasonable in a scripting language, let alone branching
on it — and that is before adding the constraints ITC2019 actually scores.

**It solves a relaxation of UCTP.** Absent from the formulation:

| ITC2019 feature | Status in model 0 |
| --- | --- |
| room capacity vs. class size | ignored (capacity is dropped in the ETL) |
| room availability, travel times | compressed into a single slot count per room |
| week masks, session lengths | not represented (slots are abstract, fixed length) |
| distribution constraints (hard and soft) | not parsed, not modelled |
| student clashes and travel | students are parsed, never used |
| time and room penalties | not modelled |
| instructor preferences | not modelled |
| curriculum / subpart coupling | flattened away in stage 2 |

So model 0 is a *necessary skeleton*: correct in its treatment of "one room at a time, one
teacher at a time, load limits", and silent about everything that makes a timetable good.

## 3.5 Where this leads

Two ways forward, and this repository documents both:

1. **Rebuild the exact model properly** with an open solver (PuLP + HiGHS/CBC), with a
   non-degenerate objective (ITC2019 penalties) and a variable-reduction scheme — the same
   idea that [Rappos et al. (2022)](https://doi.org/10.1007/s10951-021-00715-5) exploit at
   competition level: only generate variables for *promising* (room, time) pairs, fix classes
   to their current assignment and re-optimise a neighbourhood. That is milestone M2/M4.
2. **Abandon the monolithic exact model** for a metaheuristic that can evaluate the full
   ITC2019 objective cheaply: the genetic algorithm of
   [04](04-ga-approach.md), which searches over exactly the same `(instructor, room, time)`
   triples but never builds the full variable matrix — milestone M3.

---

Previous: [02 — data pipeline](02-data-pipeline.md) · Next: [04 — the GA approach](04-ga-approach.md) · Back to [README](../README.md)
