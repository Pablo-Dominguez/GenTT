"""Fitness: hard violations plus the ITC2019 penalty decomposition (docs/04 §4.5).

The decomposition mirrors the competition's objective so that results stay comparable::

    cost(G) = sum_h M_h * V_h(G) + w_time*P_time + w_room*P_room + w_dist*P_dist + w_student*P_student
    fit(G)  = -cost(G)
"""
from __future__ import annotations

from dataclasses import dataclass

from .encoding import Chromosome, Gene

__all__ = [
    "Weights",
    "Penalty",
    "Evaluation",
    "evaluate",
    "lexicographic_key",
    "time_penalty",
    "room_penalty",
]


@dataclass(frozen=True, slots=True)
class Weights:
    """The per-instance objective weights (``<optimization>`` in the ITC2019 XML)."""

    time: int = 4
    room: int = 1
    distribution: int = 15
    student: int = 5

    @classmethod
    def from_instance(cls, instance: object) -> "Weights":
        """Read the weights from a parsed ITC2019 ``Problem`` (``ETL.problem.Optimization``)."""
        optimization = getattr(instance, "optimization", None)
        if optimization is None:
            raise TypeError("instance has no `optimization` attribute; pass Weights explicitly")
        return cls(
            time=optimization.time_weight,
            room=optimization.room_weight,
            distribution=optimization.distribution_weight,
            student=optimization.student_weight,
        )


@dataclass(slots=True)
class Penalty:
    """The four penalty components, kept separate so that improvements are attributable."""

    time: float = 0.0
    room: float = 0.0
    distribution: float = 0.0
    student: float = 0.0

    def total(self, weights: Weights) -> float:
        """Weighted sum, i.e. the number an ITC2019 comparison would report."""
        return (
            weights.time * self.time
            + weights.room * self.room
            + weights.distribution * self.distribution
            + weights.student * self.student
        )

    def __add__(self, other: "Penalty") -> "Penalty":
        return Penalty(
            time=self.time + other.time,
            room=self.room + other.room,
            distribution=self.distribution + other.distribution,
            student=self.student + other.student,
        )


@dataclass(slots=True)
class Evaluation:
    """Everything the search needs to know about one chromosome."""

    n_violations: int
    penalty: Penalty
    cost: float
    penalised_cost: float

    @property
    def feasible(self) -> bool:
        return self.n_violations == 0

    def __str__(self) -> str:
        return (
            f"violations={self.n_violations} penalty={self.cost:.1f} "
            f"(time={self.penalty.time:.1f}, room={self.penalty.room:.1f}, "
            f"dist={self.penalty.distribution:.1f}, student={self.penalty.student:.1f})"
        )


def lexicographic_key(evaluation: Evaluation) -> tuple[int, float]:
    """Ordering key for selection: feasibility first, then weighted penalty.

    This is the "safer default" mentioned in docs/04 §4.5 — it needs no big-M tuning and it
    behaves like an infinitely steep penalty ramp.
    """
    return (evaluation.n_violations, evaluation.cost)


def evaluate(
    chromosome: Chromosome,
    instance: object,
    weights: Weights,
    *,
    big_m: float = 1e6,
    use_lexicographic: bool = False,
) -> Evaluation:
    """Score a chromosome (docs/04 §4.5, Algorithm 5).

    Pseudocode::

        (pheno, violations) = decode(chromosome)
        penalty = time + room + distribution + student components, each weighted
        cost    = sum(big_m * severity for violations) + penalty.total(weights)
        return Evaluation(len(violations), penalty, penalty.total(weights), cost)

    With ``use_lexicographic`` the returned ``penalised_cost`` is the lexicographic key
    flattened to a float only for logging; selection should use
    :func:`lexicographic_key` in that case.
    """
    raise NotImplementedError("Fitness evaluation is milestone M3 — see docs/04 §4.5")


def time_penalty(gene: Gene, *, slots_per_day: int = 288) -> float:
    """Penalty for the wall-clock start time of one placement (docs/04 §4.5).

    The ITC2019 ``time`` penalty grows with how early or how late a class starts; the exact
    curve is defined by the competition scoring and is implemented in milestone M5.
    """
    raise NotImplementedError("Time penalty is milestone M3/M5 — see docs/04 §4.5")


def room_penalty(gene: Gene, *, class_size: int, room_capacity: int) -> float:
    """Penalty for wasted room capacity, ``capacity - class_size`` when positive."""
    if room_capacity < class_size:
        raise ValueError("room_penalty is undefined for an infeasible (over-full) room")
    return float(room_capacity - class_size)
