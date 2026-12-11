"""Decoder and feasibility repair (docs/04 §4.4, Algorithm 4).

The decoder audits a chromosome — it builds the occupancy structures and reports violations;
it never invents assignments. Repair is the greedy, violation-driven pass that keeps the
population near-feasible.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Iterable, Iterator

from .encoding import Chromosome, Domain, Gene

__all__ = [
    "VIOLATION_KINDS",
    "Violation",
    "Phenotype",
    "decode",
    "repair",
    "occupancy_key",
]

#: Every hard-constraint family the decoder reports (docs/04 §4.5).
VIOLATION_KINDS = (
    "room",
    "instructor",
    "group",
    "capacity",
    "availability",
    "distribution",
    "load",
)


@dataclass(frozen=True, slots=True)
class Violation:
    """One hard-constraint violation, tied to the sections that cause it."""

    kind: str
    sections: tuple[int, ...]
    severity: float = 1.0

    def __post_init__(self) -> None:
        if self.kind not in VIOLATION_KINDS:
            raise ValueError(f"unknown violation kind {self.kind!r}; expected one of {VIOLATION_KINDS}")
        if not self.sections:
            raise ValueError("a violation must reference at least one section")

    def involves(self, section: int) -> bool:
        return section in self.sections


@dataclass(slots=True)
class Phenotype:
    """The decoded timetable plus the occupancy structures used for delta evaluation."""

    assignment: dict[int, Gene] = field(default_factory=dict)
    room_occ: dict[tuple[int, int, int], set[int]] = field(default_factory=dict)
    instructor_occ: dict[tuple[int, int, int], set[int]] = field(default_factory=dict)
    group_occ: dict[tuple[object, int, int], set[int]] = field(default_factory=dict)
    load: dict[int, int] = field(default_factory=dict)

    def assigned(self) -> Iterator[tuple[int, Gene]]:
        return iter(self.assignment.items())


def occupancy_key(gene: Gene, *, weeks: int | None = None) -> tuple[int, int, int]:
    """The ``(room_or_instructor, start, weeks)`` key used by the occupancy maps.

    Kept trivial and separate so that the incremental-evaluation trick of docs/04 §4.5 can be
    implemented (and unit-tested) against a single definition of "same moment".
    """
    return (gene.room, gene.start, gene.weeks if weeks is None else weeks)


def decode(chromosome: Chromosome, instance: object) -> tuple[Phenotype, list[Violation]]:
    """Decode a chromosome into a phenotype and its list of hard violations.

    Pseudocode::

        pheno = Phenotype()
        for section, gene in chromosome.scheduled():
            add gene to room_occ[occupancy_key(gene)]
            add gene to instructor_occ[(gene.instructor, gene.start, gene.weeks)]
            add gene to group_occ[(group(section), gene.start, gene.weeks)]
            load[gene.instructor] += credit_units(section)
        violations = [violations found while filling those maps]
                  + [unscheduled sections] + [capacity] + [availability] + [distribution]

    Complexity: ``O(|L| + #violations)`` — one pass, no pair enumeration beyond the clashing
    sets themselves.
    """
    raise NotImplementedError("Decoding is milestone M3 — see docs/04-ga-approach.md §4.4")


def repair(
    chromosome: Chromosome,
    instance: object,
    domains: Domain,
    *,
    rng: random.Random | None = None,
    sample_size: int = 64,
) -> Chromosome:
    """Greedy violation repair; returns a new chromosome (docs/04 §4.4, Algorithm 4).

    Pseudocode::

        (pheno, violations) = decode(chromosome)
        if not violations: return chromosome.copy()
        for each gene in order of decreasing damage:
            remove it from the occupancy maps
            g_l* = argmin over candidates of [ M_hard * new_violations + delta_penalty ]
            insert g_l* and write it back into the chromosome     # Lamarckian

    The caller (:mod:`drafts.ga.operators`) decides whether to keep the repaired child: repair
    is only accepted when it does not increase the number of hard violations.
    """
    raise NotImplementedError("Repair is milestone M3 — see docs/04-ga-approach.md §4.4")


def violations_by_section(violations: Iterable[Violation]) -> dict[int, int]:
    """Count how many violations each section participates in.

    Implemented, because both the repair ordering and the diagnostics of §4.9 need it and it
    carries no modelling decision.
    """
    counts: dict[int, int] = {}
    for violation in violations:
        for section in violation.sections:
            counts[section] = counts.get(section, 0) + 1
    return counts
