"""Encoding of a timetable: genes, chromosomes and placement domains.

This module is the **specification** of [docs/04 §4.3](../../docs/04-ga-approach.md) and
Algorithm 3. The dataclasses are real and usable; the search functions raise
``NotImplementedError`` on purpose — see [README.md](README.md).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Iterator, Sequence

__all__ = [
    "Gene",
    "Chromosome",
    "Domain",
    "precompute_domains",
    "initialise",
]


@dataclass(frozen=True, slots=True)
class Gene:
    """One placement: the instructor, room, start slot and week mask of a single section.

    ``weeks == 0`` is the conventional "every week of the term" mask, which keeps the
    prototype's simplification (fixed-length, all-week sessions) representable while leaving
    room for the real bit masks required by milestone M1.
    """

    instructor: int
    room: int
    start: int
    weeks: int = 0

    def __post_init__(self) -> None:
        for name in ("instructor", "room", "start"):
            value = getattr(self, name)
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} must be an int, got {type(value).__name__}")
            if value < 0:
                raise ValueError(f"{name} must be non-negative, got {value}")
        if self.weeks < 0:
            raise ValueError(f"weeks must be a non-negative mask, got {self.weeks}")


@dataclass(slots=True)
class Chromosome:
    """A candidate timetable: one gene per section, position-indexed by section.

    Position indexing is what makes crossover and mutation type-safe (docs/04 §4.3): gene
    ``i`` always refers to section ``i``, so any mixing of two parents keeps every section
    assigned exactly once. ``None`` means "unscheduled" and is allowed only transiently.
    """

    genes: list[Gene | None] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.genes)

    def __iter__(self) -> Iterator[Gene | None]:
        return iter(self.genes)

    def __getitem__(self, index: int) -> Gene | None:
        return self.genes[index]

    def __setitem__(self, index: int, gene: Gene | None) -> None:
        self.genes[index] = gene

    def copy(self) -> "Chromosome":
        return Chromosome(genes=list(self.genes))

    @classmethod
    def empty(cls, n_sections: int) -> "Chromosome":
        """An unassigned chromosome with ``n_sections`` positions."""
        if n_sections < 0:
            raise ValueError("n_sections must be non-negative")
        return cls(genes=[None] * n_sections)

    def scheduled(self) -> Iterator[tuple[int, Gene]]:
        """Yield ``(section, gene)`` for every scheduled section."""
        for section, gene in enumerate(self.genes):
            if gene is not None:
                yield section, gene

    def n_unscheduled(self) -> int:
        return sum(1 for gene in self.genes if gene is None)


@dataclass(slots=True)
class Domain:
    """Feasible placements per section, precomputed once per instance.

    ``placements[l]`` holds every ``Gene``-shaped candidate for section ``l`` after applying
    room availability, capacity and the class's own allowed rooms/times (docs/04 §4.3).
    ``sample_size`` bounds the enumeration so that repair stays linear-ish (§4.4).
    """

    placements: dict[int, tuple[Gene, ...]] = field(default_factory=dict)
    sample_size: int = 64

    def __len__(self) -> int:
        return len(self.placements)

    def candidates(self, section: int, rng: random.Random | None = None) -> Sequence[Gene]:
        """Return the candidate genes of ``section``, sampled when the domain is large."""
        placements = self.placements[section]
        if len(placements) <= self.sample_size or rng is None:
            return placements
        return rng.sample(placements, self.sample_size)


def precompute_domains(instance: object, *, sample_size: int = 64) -> Domain:
    """Build the per-section placement domains (docs/04 §4.3, Algorithm 3).

    Pseudocode::

        for each section l:
            D_l = { (r, s, w) : room r available at (s, w), lambda_l <= capacity(r) }
                  ∩ candidate rooms of l ∩ allowed times of l

    Args:
        instance: the modelling instance (a ``custom_schedule.schedule.Schedule`` today; a
            richer object once milestone M1 carries capacity and availability through).
        sample_size: cap used by :meth:`Domain.candidates`.

    Returns:
        A :class:`Domain` covering every section of ``instance``.
    """
    raise NotImplementedError(
        "Domain precomputation is milestone M3 — see docs/04-ga-approach.md §4.3"
    )


def initialise(
    instance: object,
    population_size: int,
    *,
    domains: Domain | None = None,
    p_greedy: float = 0.5,
    rng: random.Random | None = None,
) -> list[Chromosome]:
    """Create the initial population (docs/04 §4.3, Algorithm 3).

    Pseudocode::

        repeat P times:
            G = []
            for each section l in a random order:
                if Bernoulli(p_greedy): g_l = best of a random sample of D_l minimising penalty
                else:                   g_l = uniform sample of D_l
            G = repair(G)
            accept G

    A fraction ``p_greedy`` of the population is seeded greedily (near-feasible), the rest is
    uniform (diversity). Repair is :func:`drafts.ga.decoder.repair`.
    """
    raise NotImplementedError("Population initialisation is milestone M3 — see docs/04 §4.3")
