# 4. The proposed approach: a genetic algorithm over the assignment tensor

This is the design document for the part of the project that was specified but not
implemented. It is written to be implementable as-is: every algorithm below is given as
pseudocode, every parameter has a suggested value, and the intended Python API lives in
[`drafts/ga/`](../drafts/ga/). The exploratory notebook that preceded this write-up is
[`notebooks/ga_exploration.ipynb`](../notebooks/ga_exploration.ipynb).

Related literature: Colorni, Dorigo and Maniezzo (1991) for genetic algorithms applied to
timetabling, Lewis (2008) for the metaheuristic landscape, Rappos et al. (2022) for the
MIP + local-search hybrid that placed second at ITC2019, and Müller et al. (2024) for the
dataset and the state of the art — full entries in [references](references.md).

## 4.1 Why a metaheuristic

[03](03-milp-model0.md) established two facts about the exact approach:

- the monolithic model needs `|J|·|K|·|L|` binaries — 4.6·10⁸ on the real instance — and
- the objective it optimises (minimise the number of assignments) is constant on the feasible
  region, so it cannot express timetable quality.

Both are structural, not implementation details. A method that evaluates a *given* timetable
in linear time, and improves it with local moves, sidesteps the first problem entirely and
can afford to score the real ITC2019 objective. That is the role of the genetic algorithm.

## 4.2 Design principles

1. **The chromosome is the timetable.** Every gene is a complete assignment
   (section, instructor, room, start slot); nothing is left implicit for the decoder to
   invent. Cheap, exact fitness evaluation, and no "decode twice, get two answers".
2. **Score exactly what the competition scores.** The fitness function recreates the ITC2019
   penalty (time, room, distribution, student) and reports hard violations separately, so the
   algorithm can be compared with published results.
3. **Repair, don't forbid.** Operators may produce clashing children; a fast repair pass fixes
   the cheapest conflicts and writes the fix back into the genotype (Lamarckian), keeping the
   population feasible most of the time without constraining the operators.
4. **Incremental evaluation.** Moves touch a handful of genes; fitness is updated by delta
   through occupancy dictionaries, never recomputed from scratch inside the inner loop.
5. **Hybridise at the end.** A genetic algorithm finds good regions; a small MIP executed on a
   neighbourhood (fix-and-optimise) polishes them. That is the ITC2019 winning pattern.

## 4.3 Representation

**Sets.** Sections `l ∈ L` (1 239 for the bundled instance), instructors `j ∈ J` (569),
rooms `r ∈ R` (80), start slots `s ∈ S` (the 7 × 288 day/slot grid), weeks masks `w`.

**Gene.** For section `l`:

```
g_l  =  ( j, r, s, w )        instructor, room, start slot, week mask
```

`g_l = ⊥` marks "unscheduled" and is allowed only transiently (it scores one hard violation).

**Chromosome.** A list `G = [g_0, …, g_{|L|−1}]`, position-indexed by section. Position
indexing gives two properties for free: no section can be duplicated or lost by crossover, and
the phenotype is a direct array lookup.

**Domains.** The parser gives each class its allowed rooms (`candidate_rooms`) and allowed
times (`available_slots`); when a class declares none, the domain is the full grid subject to
room availability. Domains are precomputed once per instance:

```
D_l = { (r, s, w) : room r available at (s, w)  ∧  λ_l ≤ capacity(r) }
      ∩ (candidate rooms of l) ∩ (allowed times of l)
```

For `agh-fis-spr17`, only 651 of 1 239 classes declare candidate rooms, so most domains are
large — the reason domain reduction (M1) is worth doing before implementing the GA.

**Session length.** A gene occupies `length_l` consecutive slots. The prototype's timeslots
have a fixed length, so the first implementation can treat every session as one slot and
revisit blocks in M3.5.

```text
Algorithm 3 — initialise(instance, P) → population
  D ← precompute_domains(instance)                 # per-section feasible (room, slot, weeks)
  pop ← ∅
  repeat P times:
      G ← [ ]
      for each section l in a random order:
          if Bernoulli(p_greedy):                                          # greedy seeding
              g_l ← argmin over a random sample S ⊂ D_l of Δpenalty(G ∪ {g_l})
          else:                                                            # diversity
              g_l ← uniform sample of D_l
          append g_l to G
      G ← repair(G, instance)                                             # Algorithm 4
      pop ← pop ∪ { individual(G, fitness(G)) }                           # Algorithm 5
  return pop
```

Seeding a fraction of the population greedily (λ-greedy, or "one clash-free choice in a random
order") dramatically shortens time-to-first-feasible; the rest is uniform to keep diversity.

## 4.4 Decoding and feasibility repair

The decoder does not invent an assignment; it *audits* one. It walks the chromosome once,
builds the occupancy structures, and returns (a) the phenotype and (b) the list of violated
constraints:

```
room_occ[(r, s, w)]      → set of sections using room r at (s, w)
instr_occ[(j, s, w)]     → set of sections taught by j at (s, w)
group_occ[(sp, s, w)]    → set of sections of subpart/course sp at (s, w)   (curriculum clashes)
load[j]                  → Σ λ_l over the sections of instructor j
```

Repair is a greedy, violation-driven pass (Algorithm 4). Prioritising the worst gene and
moving it to the least-damaging feasible value is the min-conflicts idea, and it keeps the
population near-feasible without burning generations.

```text
Algorithm 4 — repair(G, instance, D) → G'
  (pheno, violations) ← decode(G)
  if violations is empty: return G'
  order violations by decreasing "damage" (number of clashes the gene participates in)
  for each gene g_l in that order:
      if g_l no longer participates in a violation: continue
      remove g_l from the occupancy structures
      g_l* ← argmin over (r, s, w) ∈ D_l of [ M_hard · new_violations(g_l) + Δpenalty ]
      if no value removes the violation:
          g_l* ← the value with the fewest new violations (may stay in conflict)
      insert g_l* into the occupancy structures; write g_l* into G'      # Lamarckian
  return G'
```

Two details matter in practice. First, `D_l` is *sampled* (say 64 candidates) instead of
enumerated when large, which turns repair from `O(|D|·|L|)` into `O(64 · |violations|)`.
Second, the repaired child is only accepted if it does not increase the number of hard
violations; otherwise the child keeps its un-repaired form and is scored, selected and
repaired again later. Pure repair would destroy the ability to cross a valley of
infeasibility, which is exactly the ability a population-based method is good at.

## 4.5 Fitness

Fitness is the negative of a penalised cost, decomposed like the ITC2019 objective so that
numbers stay comparable with published results:

```
cost(G) = Σ_{h ∈ H} M_h · V_h(G)                        hard violations, big-M
        + w_time    · P_time(G)                         start-time penalty
        + w_room    · P_room(G)                         wasted-capacity penalty
        + w_dist    · P_dist(G)                         soft distribution penalty
        + w_student · P_student(G)                      student clashes + travel
fit(G)  = − cost(G)
```

with the violation counters

| `h` | `V_h(G)` counts |
| --- | --- |
| `room` | pairs of sections in the same room at overlapping time |
| `instructor` | pairs of sections of the same instructor at overlapping time |
| `group` | curriculum/subpart clashes (two classes a student must attend at once) |
| `capacity` | sections whose class size exceeds their room capacity |
| `availability` | placements in unavailable room periods or disallowed times |
| `distribution` | violations of `required="true"` distribution constraints |
| `load` | `Σ_j max(0, load[j] − σ_j)` |

Hard constraints are not given infinite cost: `M_h = M_0 · (1 + γ · gen / G_max)` grows with
the generation counter, so early generations explore and late ones insist on feasibility. A
lexicographic variant — compare `(violations, penalty)` tuples — is the safer default and is
what [`drafts/ga/fitness.py`](../drafts/ga/fitness.py) documents.

```text
Algorithm 5 — evaluate(G, instance) → (fit, violations, penalty)
  (pheno, V) ← decode(G)                      # single pass, O(|L|)
  P_time    ← Σ_l time_penalty(g_l)
  P_room    ← Σ_l wasted_capacity_penalty(g_l)
  P_dist    ← Σ_{soft distribution c} dist_penalty(c, pheno)
  P_student ← Σ_{course pair p} conflict_penalty(p, pheno)
  penalty   ← w_time·P_time + w_room·P_room + w_dist·P_dist + w_student·P_student
  return (−(Σ_h M_h·V_h + penalty), V, penalty)
```

`P_student` is the expensive term (13 415 requests for the bundled instance, up to hundreds of
thousands of pair checks per evaluation). Two mitigations are required for a usable
implementation: precompute, once per instance, the number of students that would clash for
every pair of *sections* (a sparse matrix, `O(Σ_students |courses|²)`), and update it
incrementally on a move — which brings an evaluation from seconds to microseconds.

## 4.6 Operators

**Selection.** Binary tournament (`k = 2`) over the lexicographic key `(violations, penalty)`,
plus elitism: the best `μ = 2` individuals survive untouched, which guarantees monotone
convergence of the best-so-far and makes runs reproducible.

**Crossover.** Because genes are position-indexed by section, *any* mixing of two parents is
type-safe: pick a random subset of sections and swap genes.

- *Uniform* crossover (each section swapped with probability ½) explores freely.
- *Block* crossover swaps contiguous runs of sections belonging to the same course/subpart,
  preserving couplings that the problem cares about (a 3-class course arrives as a block).
- *Cut-point* crossover (two points, as in the notebook prototype) is kept as a cheap third
  variant; it behaves like block crossover when sections of a course are adjacent.

The operator is chosen per child from a small distribution (e.g. 0.4 / 0.4 / 0.2).

**Mutation.** Four neighbourhoods, applied with independent probabilities:

| Neighbourhood | Move | Purpose |
| --- | --- | --- |
| reassign instructor | `j → j'`, respecting `σ_j` | fixes load and preference penalties |
| move in time | `(r, s, w) → (r, s', w)` | fixes clashes and improves the time penalty |
| change room | `(r, s, w) → (r', s, w)` | fixes capacity waste |
| swap | exchange the (room, slot) of two sections | escapes situations where every single move violates something |

`swap` is the operator that makes the search actually work: in a tight timetable almost every
single-gene move is infeasible, but two sections exchanging slots leaves the room occupancy
untouched. It is the same reasoning that makes local search effective on this problem
(Lewis, 2008), and it maps directly onto the eject-and-reinsert chains used in
[Rappos et al. (2022)](https://doi.org/10.1007/s10951-021-00715-5).

**Diversification.** If the best fitness does not improve for `T_stall` generations: raise the
mutation rate, re-seed the worst 20 % of the population from Algorithm 3, and reset the
adaptive big-M to its exploratory value.

```text
Algorithm 6 — genetic_algorithm(instance, params) → best individual
  D    ← precompute_domains(instance)                # once, shared by all operators
  pop  ← initialise(instance, params.P)              # Algorithm 3
  best ← argmin_{G ∈ pop} key(G)
  for gen in 1 … params.G_max:
      M ← M_0 · (1 + γ · gen / G_max)                # if using big-M instead of lexicographic
      children ← ∅
      while |children| < params.P − params.μ:
          p1, p2 ← tournament(pop, k = 2), tournament(pop, k = 2)
          c1, c2 ← crossover(p1, p2)                 # uniform | block | two-point
          mutate(c1, params); mutate(c2, params)     # four neighbourhoods
          for c in (c1, c2):
              c' ← repair(c) if improves_violations(repair(c), c) else c
              children ← children ∪ {c'}
      pop ← elitism(best μ of pop) ∪ children
      for each G in children: evaluate(G)            # Algorithm 5, incremental
      if no improvement for T_stall generations: diversify(pop)
      best ← min(best, argmin_{G ∈ pop} key(G))       # keep the best feasible seen
      if budget_exhausted(): break
  return (best, best_polished) where best_polished ← fix_and_optimise(best)   # Algorithm 7
```

## 4.7 Matheuristic extension: fix-and-optimise

A genetic algorithm converges to a good region but stops improving on the last few per cent.
The ITC2019 runner-up exploited the complementary strength — an exact solver on a small
neighbourhood — and that is the natural next step here, reusing the formulation of
[03](03-milp-model0.md) once it is corrected (non-degenerate objective, penalties included,
open solver).

```text
Algorithm 7 — fix_and_optimise(G, instance, D, rounds) → G*
  G* ← G
  repeat rounds times:
      # 1. free a neighbourhood: sections in conflict + a random K% of the rest
      Free ← conflicting_sections(G*) ∪ sample(sections, params.lns_fraction)
      # 2. fix everything else, keep their occupancy
      Fix  ← sections \ Free
      # 3. build the sub-MIP over Free only
      #    variables x[j, r, s, w] for (l ∈ Free, (r, s, w) ∈ D_l)
      #    constraints: room/instructor/group capacity minus the load of Fix,
      #                 the ITC2019 penalties as the objective
      sub ← build_sub_model(Free, Fix, instance)
      # 4. solve to optimality (or a short time limit) and accept if it improves
      sol ← solve(sub, time_limit = params.sub_mip_seconds)
      if cost(sol) < cost(G*): G* ← sol
  return G*
```

The two-stage structure of Rappos et al. is recovered by calling Algorithm 7 with a large
neighbourhood first (stage 1: reach feasibility) and a small one afterwards (stage 2: polish).
The expected payoff is largest exactly where the GA is weakest — the distribution and student
penalties, which are linear constraints once the neighbourhood is small enough.

## 4.8 Cost model and parameter defaults

The design is only credible if it fits a laptop. With `|L| = 1 239`, a population of 120 and
delta evaluation, one generation touches `P − μ ≈ 118` children × `O(#mutations)` gene updates,
each `O(1)` amortised through the occupancy maps — tens of thousands of operations, i.e.
milliseconds. The expensive parts are one-off:

| Cost centre | Complexity | Bundled instance |
| --- | --- | --- |
| domain precomputation | `O(Σ_l |D_l|)` | 1 239 × ≤1 005 samples, memoised |
| clash matrix (student pairs) | `O(Σ_students_req²)` | ≈ 10⁵ pairs from 13 415 requests |
| one full evaluation | `O(|L| + #pairs)` | once per child before delta kicks in |
| one generation | `O(P · mutations)` | ≈ 10⁴ map updates |
| repair pass | `O(64 · |violations|)` | proportional to infeasibility, not to `|L|` |

Suggested starting parameters (to be tuned in M3):

| Parameter | Default | Rationale |
| --- | --- | --- |
| population `P` | 120 | diversity vs. generations per second |
| elitism `μ` | 2 | guarantees best-so-far monotonicity |
| tournament size `k` | 2 | mild selection pressure |
| `p_greedy` (seeding) | 0.5 | half the initial population near-feasible |
| crossover mix | 0.4 uniform / 0.4 block / 0.2 two-point | explore + preserve course blocks |
| mutation rates | 0.02 per neighbourhood per child | grows ×4 after `T_stall` |
| `T_stall` | 50 generations | triggers diversification |
| generations `G_max` | 2 000, or 30 min wall clock | reproducible vs. useful |
| `M_0` / `γ` (big-M ramp) | `10⁶` / 1.0 | or lexicographic ordering |
| repair sample size | 64 | keeps repair linear-ish |
| LNS neighbourhood `K` | 5–10 % of sections | sub-MIP solvable in a few seconds |
| sub-MIP time limit | 30 s | fix-and-optimise cadence |

## 4.9 How it will be validated

1. **Feasibility rate.** Fraction of runs ending with zero hard violations — must be 100 %
   before any quality claim.
2. **Penalty decomposition.** Report `P_time`, `P_room`, `P_dist`, `P_student` separately, so
   improvements are attributable rather than aggregate.
3. **Controlled comparison.** On the notebook-scale instance (12 × 32 × 27), the GA must reach
   the same *objective value* as the exact model 0 — that is the unit test of the objective
   implementation.
4. **Real instance.** Run on `agh-fis-spr17` and report the ITC2019 penalty with the
   instance's own weights, next to the published best-known value
   ([Müller et al., 2024](https://doi.org/10.1007/s10951-023-00801-w)).
5. **Determinism.** Fixed seeds reproduce a run bit-for-bit; runs report `Schedule.uuid`,
   seed and parameter set.

## 4.10 Open questions and risks

| Risk | Mitigation planned |
| --- | --- |
| Penalty landscape dominated by distribution constraints not yet parsed | implement `<distributions>` before claiming comparisons (M1) |
| Student penalty too slow at ITC2019 scale | sparse pair matrix + delta evaluation (see §4.5) |
| Instructor count is synthetic in the ETL | derive it from data, or treat it as a decision variable (M1) |
| Repair may homogenise the population | accept only non-worsening repairs (§4.4) |
| GA best is still far from a tuned LNS solver | Algorithm 7, and honest reporting of the gap |
| Session blocks (multi-slot classes) not represented | extend genes to `(start, length)` in M3.5 |

## 4.11 Where the code goes

[`drafts/ga/`](../drafts/ga/) contains the API this document describes — typed dataclasses,
signatures, and the pseudocode from each algorithm restated as a docstring — with every body
raising `NotImplementedError`. That is deliberate: the draft fixes the interfaces (so the
algorithms above are unambiguous) without pretending an implementation exists. Milestone M3
in [05-roadmap](05-roadmap.md) is "fill in those bodies, keep the tests green".

| Module | Implements |
| --- | --- |
| [`drafts/ga/encoding.py`](../drafts/ga/encoding.py) | §4.3 — `Gene`, `Chromosome`, domain precomputation |
| [`drafts/ga/decoder.py`](../drafts/ga/decoder.py) | §4.4 — Algorithm 4 |
| [`drafts/ga/fitness.py`](../drafts/ga/fitness.py) | §4.5 — Algorithm 5 |
| [`drafts/ga/operators.py`](../drafts/ga/operators.py) | §4.6 — selection, crossover, mutation, repair hook |
| [`drafts/ga/algorithm.py`](../drafts/ga/algorithm.py) | §4.6–4.7 — Algorithms 6 and 7 |

---

Previous: [03 — model 0 (MILP)](03-milp-model0.md) · Next: [05 — roadmap](05-roadmap.md) · Back to [README](../README.md)



