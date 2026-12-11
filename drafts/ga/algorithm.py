"""The search drivers: the genetic algorithm (Algorithm 6) and its matheuristic extension
(Algorithm 7). See [docs/04 §4.6–4.7](../../docs/04-ga-approach.md).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Sequence

from .encoding import Chromosome
from .fitness import Evaluation, Weights

__all__ = ["Params", "Result", "genetic_algorithm", "fix_and_optimise"]


@dataclass(frozen=True, slots=True)
class Params:
    """Tunable parameters, with the defaults suggested in docs/04 §4.8."""

    population_size: int = 120
    elitism: int = 2
    tournament_size: int = 2
    p_greedy: float = 0.5
    crossover_mix: tuple[float, float, float] = (0.4, 0.4, 0.2)  # uniform / block / two_point
    mutation_rate: float = 0.02
    stall_generations: int = 50
    max_generations: int = 2000
    time_budget_seconds: float = 1800.0
    big_m: float = 1e6
    big_m_ramp: float = 1.0
    lexicographic: bool = True
    #: Fraction of sections freed in each fix-and-optimise round (Algorithm 7).
    lns_fraction: float = 0.075
    sub_mip_seconds: float = 30.0

    def __post_init__(self) -> None:
        if self.population_size < 1:
            raise ValueError("population_size must be >= 1")
        if not 0 <= self.elitism < self.population_size:
            raise ValueError("elitism must be in [0, population_size)")
        if len(self.crossover_mix) != 3 or abs(sum(self.crossover_mix) - 1.0) > 1e-9:
            raise ValueError("crossover_mix must hold three probabilities summing to 1")
        if not 0.0 < self.lns_fraction <= 1.0:
            raise ValueError("lns_fraction must be in (0, 1]")


@dataclass(slots=True)
class Result:
    """Outcome of a run, shaped so that it can be logged as JSON (docs/04 §4.9)."""

    best: Chromosome
    best_evaluation: Evaluation
    history: list[float] = field(default_factory=list)
    generations: int = 0
    evaluations: int = 0
    polished: Chromosome | None = None
    polished_evaluation: Evaluation | None = None

    @property
    def improved_by_matheuristic(self) -> bool:
        if self.polished_evaluation is None:
            return False
        return self.polished_evaluation.penalised_cost < self.best_evaluation.penalised_cost


def genetic_algorithm(
    instance: object,
    params: Params | None = None,
    *,
    weights: Weights | None = None,
    rng: random.Random | None = None,
) -> Result:
    """Run the genetic algorithm (docs/04 §4.6, Algorithm 6).

    Pseudocode::

        D    = precompute_domains(instance)
        pop  = initialise(instance, params.population_size, domains=D)
        best = argmin key(G) over pop
        for generation in 1 .. params.max_generations:
            children = []
            while len(children) < population_size - elitism:
                p1, p2 = tournament(pop), tournament(pop)
                c1, c2 = crossover(p1, p2) picks a kind from params.crossover_mix
                mutate(c1), mutate(c2)
                keep each child repaired only if repair does not increase violations
            pop = elitism(best `elitism` individuals) + children
            if no improvement for params.stall_generations: diversify(pop)
            best = min(best, argmin key(G) over pop)
        return Result(best, ...)
    """
    raise NotImplementedError("The GA loop is milestone M3 — see docs/04-ga-approach.md §4.6")


def fix_and_optimise(
    chromosome: Chromosome,
    instance: object,
    params: Params | None = None,
    *,
    weights: Weights | None = None,
    rng: random.Random | None = None,
) -> tuple[Chromosome, Evaluation]:
    """Polish a timetable with sub-MIP neighbourhoods (docs/04 §4.7, Algorithm 7).

    Pseudocode::

        G* = chromosome
        repeat rounds:
            Free = conflicting sections of G* + a random params.lns_fraction of the rest
            Fix  = sections minus Free; keep their occupancy
            sub  = sub-MIP over Free with the residual capacities of Fix and the ITC2019
                   penalties as objective (build_sub_model)
            sol  = solve(sub, time_limit=params.sub_mip_seconds)
            if cost(sol) < cost(G*): G* = sol
        return G*

    This is where the project joins the approach of Rappos et al. (2022); it depends on the
    open-solver port of model 0 (milestone M2).
    """
    raise NotImplementedError(
        "Fix-and-optimise is milestone M4 — it needs the open-solver sub-model of milestone M2"
    )
