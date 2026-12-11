"""Draft of the genetic algorithm specified in [docs/04](../../docs/04-ga-approach.md).

Status: **design draft, not an implementation.** The dataclasses and the trivial helpers are
real; every search routine raises ``NotImplementedError`` with a pointer to the section of the
design document that specifies it. See [README.md](README.md) and milestone M3 in
[docs/05-roadmap.md](../../docs/05-roadmap.md).
"""
from __future__ import annotations

from .algorithm import Params, Result, fix_and_optimise, genetic_algorithm
from .decoder import Phenotype, Violation, decode, repair, violations_by_section
from .encoding import Chromosome, Domain, Gene, initialise, precompute_domains
from .fitness import Evaluation, Penalty, Weights, evaluate, lexicographic_key
from .operators import (
    block_crossover,
    mutate,
    swap_placements,
    tournament,
    two_point_crossover,
    uniform_crossover,
)

__all__ = [
    "Chromosome",
    "Domain",
    "Evaluation",
    "Gene",
    "Params",
    "Penalty",
    "Phenotype",
    "Result",
    "Violation",
    "Weights",
    "block_crossover",
    "decode",
    "evaluate",
    "fix_and_optimise",
    "genetic_algorithm",
    "initialise",
    "lexicographic_key",
    "mutate",
    "precompute_domains",
    "repair",
    "swap_placements",
    "tournament",
    "two_point_crossover",
    "uniform_crossover",
    "violations_by_section",
]

__status__ = "design draft — see docs/05-roadmap.md (milestone M3)"
