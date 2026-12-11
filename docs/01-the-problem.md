# 1. The problem: university course timetabling (UCTP)

This document fixes the vocabulary and the constraint set that the rest of the repository
assumes. It follows the formalisation used by the
[International Timetabling Competition 2019 (ITC2019)](https://www.itc2019.org/), which is
the one the bundled instance is written in; the authoritative description is
[Müller, Rudová and Müllerová (2024)](https://doi.org/10.1007/s10951-023-00801-w).

## 1.1 Informal statement

A university must schedule, for one term, every *class* that each offered course requires
(a lecture, a lab, a seminar…), assigning to each class

- a **time**: consecutive slots on a set of days, over a set of weeks;
- a **room**: a physical space with a capacity and possibly equipment;
- an **instructor**: implicitly, through the course–teacher assignment;

such that no room, no group of students and no instructor is required twice at the same
moment, all the *distribution* requirements hold ("these two classes must not overlap",
"these three must be on different days"…), and a weighted sum of *penalties* is minimised.

Even the simplified version with only room-clash and teacher-clash constraints is NP-hard: it
contains graph colouring, and the class–teacher variant is equivalent to an edge-colouring
problem (Even, Itai and Shamir, 1976). Surveys of the field and of the metaheuristics applied
to it include Schaerf (1999), Burke and Petrovic (2002), Lewis (2008) and Babaei et al.
(2015) — see [references](references.md).

## 1.2 Entities, as encoded in the ITC2019 XML format

The instance is a single XML document (a `<problem>` element validated against the ITC 2019
DTD reference carried in its header), with these elements:

| Element | Meaning | Notes |
| --- | --- | --- |
| `<problem name nrDays slotsPerDay nrWeeks>` | instance header | 15-minute granularity: `slotsPerDay="288"` |
| `<optimization time room distribution student>` | objective weights | integers, instance-specific |
| `<rooms><room id capacity>` | rooms | children `<travel room value/>`, `<unavailable days start length weeks/>` |
| `<courses><course id>` | courses | children `<config>` — alternative structures for the course |
| `<config><subpart id>` | a group of classes subject to internal rules | one config is realised, all its subparts are |
| `<subpart><class id limit parent?>` | the schedulable unit (called a *section* here) | `limit` = students; `parent` couples classes that must share a time |
| `<class><time days start length weeks/>` | allowed or pre-assigned time | absent ⇒ place anywhere |
| `<class><room id/>` | allowed rooms | absent ⇒ any room |
| `<students><student id><course id/>…` | student course requests | source of the *student* penalty |
| `<distributions><distribution type required …>` | coupling constraints between classes | hard (`required="true"`) or soft, with penalty |

Time is a triple: a **day** (0–6), a **slot** (0 … `slotsPerDay`−1) and a **week** mask (a bit
string of length `nrWeeks`). A class of `length` slots starting at `start` therefore occupies
`length` consecutive slots over `days` × `weeks`.

## 1.3 Hard constraints

A timetable is *feasible* only if all of the following hold.

1. **Room uniqueness.** Two classes cannot share a room in overlapping time.
2. **Subpart / config coherence.** Classes of the same course cannot be arranged so that a
   student would attend two of them simultaneously, and a course realises exactly one config.
3. **Availability.** A class is placed only in a room and time where that room is available
   (`<unavailable>` blocks, and travel times between rooms for back-to-back classes).
4. **Class restrictions.** `limit` must not exceed room capacity, and pre-assigned times and
   rooms (`<time>`, `<room>` children) must be respected.
5. **Distribution constraints with `required="true"`** — among the types defined by the
   format: `sameStart`, `sameTime`, `differentTime`, `sameDays`, `differentDays`,
   `sameWeeks`, `overlap`, `notOverlap`, `sameRoom`, `differentRoom`, `maxBlock`,
   `maxDayLoad`, `maxBreaks`, `maxSpan`, `minGap`, `maxDays`.

## 1.4 Soft constraints and the objective

The remaining requirements are penalised rather than forbidden, with the instance's weights:

| Penalty | What it measures |
| --- | --- |
| **time** | the wall-clock time at which classes start (early or late starts are penalised) |
| **room** | rooms used beyond the class size (wasted capacity) |
| **distribution** | violations of *soft* distribution constraints |
| **student** | student clashes: requested courses scheduled at the same time, plus travel time between consecutive classes |

The objective of an ITC2019 solution is the weighted sum

```
penalty  =  w_time · P_time  +  w_room · P_room  +  w_dist · P_dist  +  w_student · P_student
```

— exactly the four weights the parser reads into `ETL.problem.Optimization` (for the bundled
instance: 4 / 1 / 15 / 5). Lower is better, and the competition ranks the institutions by
their gap to the best known solution of each instance.

Two consequences shape this repository:

- **Feasibility is not enough.** A method that only repairs clashes produces abysmal
  penalties; the search has to trade violations against quality.
- **Penalty scales differ by orders of magnitude.** Distribution (×15) and student (×5) terms
  dominate, so an exact model must represent all of them to be comparable. Model 0
  ([03](03-milp-model0.md)) covers a reduced constraint set on purpose: it is a *formulation
  exercise*, not a competition entry.

## 1.5 Sizes and instance families

The ITC2019 dataset is a set of real university timetables contributed by institutions
worldwide, named `<institution>-<unit>-<term><year>` — the instance bundled in `ETL/` is
`agh-fis-spr17`. Scale varies by more than an order of magnitude across families: from a few
hundred classes to several thousand, with up to tens of thousands of student requests. The
bundled instance sits in the middle of that range:

| Property | `agh-fis-spr17` |
| --- | --- |
| Days × slots/day × weeks | 7 × 288 × 16 |
| Rooms | 80 |
| Courses / configs / subparts / classes | 340 / 340 / 665 / 1 239 |
| Students / requests | 1 641 / 13 415 |
| Objective weights | 4 / 1 / 15 / 5 |

Which is why the pipeline in [02](02-data-pipeline.md) exists: it turns that XML into the
compact structures that the models of [03](03-milp-model0.md) and
[04](04-ga-approach.md) consume.

---

Previous: [01 — the problem](01-the-problem.md) · Next: [02 — data pipeline](02-data-pipeline.md) · Back to [README](../README.md)

