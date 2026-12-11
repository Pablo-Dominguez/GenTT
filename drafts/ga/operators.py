"""Search operators: selection, crossover and mutation (docs/04 §4.6).

The pure, decision-free pieces are implemented (they are five-liners whose behaviour is fully
specified by the paper's description); everything that needs domains and feasibility raises
``NotImplementedError`` until milestone M3.
"""
from __future__ import annotations

import random
from typing import Mapping, Sequence

from .encoding import Chromosome, Domain

__all__ = [
    "CROSSOVER_KINDS",
    "MUTATION_KINDS",
    "tournament",
    "uniform_crossover",
    "two_point_crossover",
    "block_crossover",
    "swap_placements",
    "mutate",
]

#: Crossover variants offered by docs/04 §4.6.
CROSSOVER_KINDS = ("uniform", "block", "two_point")

#: Mutation neighbourhoods offered by docs/04 §4.6.
MUTATION_KINDS = ("reassign_instructor", "move_in_time", "change_room", "swap")


def tournament(
    population: Sequence[Chromosome],
    keys: Sequence[tuple[int, float]],
    *,
    k: int = 2,
    rng: random.Random,
) -> Chromosome:
    """Binary (or ``k``-ary) tournament selection over precomputed ordering keys.

    ``keys`` must be aligned with ``population`` (see
    :func:`drafts.ga.fitness.lexicographic_key`). Returns the best of ``k`` random draws.
    """
    if len(population) != len(keys):
        raise ValueError("population and keys must have the same length")
    if not population:
        raise ValueError("cannot select from an empty population")
    if k < 1:
        raise ValueError("tournament size k must be at least 1")
    contenders = rng.sample(range(len(population)), min(k, len(population)))
    winner = min(contenders, key=lambda index: keys[index])
    return population[winner]


def uniform_crossover(
    parent_a: Chromosome,
    parent_b: Chromosome,
    *,
    rng: random.Random,
    swap_probability: float = 0.5,
) -> tuple[Chromosome, Chromosome]:
    """Uniform crossover: each section is inherited from either parent independently.

    Position-indexed genes make this type-safe — the child keeps exactly one gene per section,
    so no repair is needed to restore the structure (docs/04 §4.6).
    """
    _check_same_length(parent_a, parent_b)
    if not 0.0 <= swap_probability <= 1.0:
        raise ValueError("swap_probability must be within [0, 1]")
    child_a = parent_a.copy()
    child_b = parent_b.copy()
    for index in range(len(parent_a)):
        if rng.random() < swap_probability:
            child_a[index], child_b[index] = parent_b[index], parent_a[index]
    return child_a, child_b


def two_point_crossover(
    parent_a: Chromosome,
    parent_b: Chromosome,
    *,
    rng: random.Random,
) -> tuple[Chromosome, Chromosome]:
    """Two cut points, middle segment exchanged — the variant used in the 2023 notebook."""
    _check_same_length(parent_a, parent_b)
    n = len(parent_a)
    if n < 2:
        return parent_a.copy(), parent_b.copy()
    left, right = sorted(rng.sample(range(n + 1), 2))
    child_a = parent_a.copy()
    child_b = parent_b.copy()
    for index in range(left, right):
        child_a[index], child_b[index] = parent_b[index], parent_a[index]
    return child_a, child_b


def block_crossover(
    parent_a: Chromosome,
    parent_b: Chromosome,
    blocks: Mapping[int, int] | None = None,
    *,
    rng: random.Random,
) -> tuple[Chromosome, Chromosome]:
    """Swap whole blocks of sections that belong to the same course/subpart (docs/04 §4.6).

    ``blocks`` maps section → block id; sections sharing a block are exchanged together, which
    preserves the couplings the problem cares about (a three-class course arrives as a unit).
    """
    raise NotImplementedError(
        "Block crossover is milestone M3 — it needs the course/subpart grouping from M1"
    )


def swap_placements(chromosome: Chromosome, i: int, j: int) -> Chromosome:
    """Exchange the placements of two sections, leaving room occupancy untouched.

    This is the operator that makes local search work on tight timetables (docs/04 §4.6):
    single-gene moves are usually infeasible, two-section swaps are not.
    """
    if i == j:
        return chromosome.copy()
    child = chromosome.copy()
    child[i], child[j] = chromosome[j], chromosome[i]
    return child


def mutate(
    chromosome: Chromosome,
    domains: Domain,
    *,
    rng: random.Random,
    rates: dict[str, float] | None = None,
) -> Chromosome:
    """Apply the neighbourhoods of docs/04 §4.6 with independent probabilities.

    Pseudocode::

        for each neighbourhood in (reassign_instructor, move_in_time, change_room, swap):
            with probability rates[neighbourhood]:
                pick the sections/gene(s) it needs and draw a new placement from the domain
                respecting the instructor load limit (sigma_j) where applicable

    ``rates`` defaults to ``{kind: 0.02 for kind in MUTATION_KINDS}``.
    """
    raise NotImplementedError("Mutation is milestone M3 — see docs/04-ga-approach.md §4.6")


def _check_same_length(parent_a: Chromosome, parent_b: Chromosome) -> None:
    if len(parent_a) != len(parent_b):
        raise ValueError(
            f"parents have different lengths ({len(parent_a)} vs {len(parent_b)}); "
            "chromosomes must be position-indexed by section"
        )
