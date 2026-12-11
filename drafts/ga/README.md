# `drafts/ga` — the genetic algorithm, as code-shaped pseudocode

This package is the executable form of [docs/04-ga-approach.md](../../docs/04-ga-approach.md).
It is deliberately **not** an implementation:

| Module | Real code | `NotImplementedError` |
| --- | --- | --- |
| [`encoding.py`](encoding.py) | `Gene`, `Chromosome`, `Domain` (dataclasses, validation, `copy`, sampling) | `precompute_domains`, `initialise` |
| [`decoder.py`](decoder.py) | `Violation`, `Phenotype`, `occupancy_key`, `violations_by_section` | `decode`, `repair` |
| [`fitness.py`](fitness.py) | `Weights`, `Penalty`, `Evaluation`, `lexicographic_key`, `room_penalty` | `evaluate`, `time_penalty` |
| [`operators.py`](operators.py) | `tournament`, `uniform_crossover`, `two_point_crossover`, `swap_placements` | `block_crossover`, `mutate` |
| [`algorithm.py`](algorithm.py) | `Params`, `Result` (with validation and the defaults of §4.8) | `genetic_algorithm`, `fix_and_optimise` |

Every stub carries, in its docstring, the pseudocode of the algorithm that must fill it, plus
the section of the design document that explains the decision behind it. That is the point: the
interfaces are frozen, so the remaining work is filling bodies, not relitigating the design.

## Why publish a draft instead of nothing

- **The design is checkable.** Read [docs/04 §4.3–4.7](../../docs/04-ga-approach.md) against
  these signatures; if something does not fit, the design has a hole.
- **The trivial parts are the parts that are certainly right.** Position-indexed chromosomes,
  uniform crossover, two-point crossover and slot swaps are five lines each and follow
  directly from the encoding; there is nothing to guess.
- **It sets the contribution bar.** Milestone M3 in [docs/05](../../docs/05-roadmap.md) is done
  when these bodies are implemented and `tests/test_ga_draft.py` grows real assertions.

## Using it

```python
from drafts.ga import Chromosome, Gene, Params, Weights

chromosome = Chromosome(genes=[Gene(instructor=0, room=1, start=8), None])
print(len(chromosome), chromosome.n_unscheduled())   # 2 1

params = Params()                                    # validates the §4.8 defaults
weights = Weights.from_instance(parsed_problem)      # 4 / 1 / 15 / 5 for agh-fis-spr17
```

Anything that needs the instance's domains, the decoder or the search loop raises
`NotImplementedError` until M3.

## Conventions

- **Sections, not courses, are the unit.** Gene `i` always belongs to section `i`; never sort,
  filter or re-order a chromosome's list.
- **Feasibility is data, not control flow.** Functions return violations and penalties; the
  caller decides whether to accept a child. No function silently repairs.
- **Seeds are explicit.** Every stochastic function takes `rng: random.Random`; no module-level
  randomness. Reproducibility is a requirement in [docs/04 §4.9](../../docs/04-ga-approach.md).
- **No dependency on `custom_schedule` yet.** The draft types the instance as `object` rather
  than importing the prototype's classes, because M1 will replace them with a richer model.
