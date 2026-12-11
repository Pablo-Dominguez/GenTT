"""Tests for the code draft in ``drafts/ga``.

Two jobs: prove the implemented pieces behave (dataclasses, crossovers, ordering), and lock the
*unimplemented* ones to their documented contract — a stub that silently starts returning
something would fail here, which is exactly the signal we want while milestone M3 is open.
"""
from __future__ import annotations

import random

import pytest

from drafts.ga import (
    Chromosome,
    Domain,
    Gene,
    Params,
    Penalty,
    Weights,
    block_crossover,
    decode,
    evaluate,
    fix_and_optimise,
    genetic_algorithm,
    initialise,
    lexicographic_key,
    mutate,
    precompute_domains,
    repair,
    swap_placements,
    tournament,
    two_point_crossover,
    uniform_crossover,
    violations_by_section,
)
from drafts.ga.decoder import Violation
from drafts.ga.fitness import Evaluation, room_penalty, time_penalty

GENES = [Gene(instructor=0, room=1, start=8), Gene(instructor=1, room=2, start=16)]
KEYS = [(0, 10.0), (1, 3.0)]          # first individual is feasible and cheaper


class TestGene:
    def test_valid(self):
        gene = Gene(instructor=3, room=2, start=24, weeks=0b11)
        assert (gene.instructor, gene.room, gene.start, gene.weeks) == (3, 2, 24, 3)

    @pytest.mark.parametrize("field, value", [("instructor", -1), ("room", -2), ("start", -3)])
    def test_negative_indices_rejected(self, field, value):
        with pytest.raises(ValueError):
            Gene(**{"instructor": 0, "room": 0, "start": 0, field: value})

    def test_non_integer_rejected(self):
        with pytest.raises(TypeError):
            Gene(instructor=0.5, room=0, start=0)

    def test_hashes_and_compares(self):
        assert Gene(0, 1, 2) == Gene(0, 1, 2)
        assert len({Gene(0, 1, 2), Gene(0, 1, 2)}) == 1


class TestChromosome:
    def test_empty(self):
        chromosome = Chromosome.empty(4)
        assert len(chromosome) == 4
        assert chromosome.n_unscheduled() == 4
        assert list(chromosome.scheduled()) == []

    def test_copy_is_a_list_copy(self):
        chromosome = Chromosome(genes=list(GENES))
        clone = chromosome.copy()
        clone[0] = None
        assert chromosome[0] == GENES[0]
        assert clone[0] is None

    def test_scheduled_skips_none(self):
        chromosome = Chromosome(genes=[GENES[0], None, GENES[1]])
        assert list(chromosome.scheduled()) == [(0, GENES[0]), (2, GENES[1])]

    def test_negative_size_rejected(self):
        with pytest.raises(ValueError):
            Chromosome.empty(-1)


class TestImplementedOperators:
    def test_uniform_crossover_preserves_structure(self):
        rng = random.Random(0)
        parent_a = Chromosome(genes=list(GENES))
        parent_b = Chromosome(genes=[GENES[1], GENES[0]])
        child_a, child_b = uniform_crossover(parent_a, parent_b, rng=rng)
        assert len(child_a) == len(child_b) == 2
        for index in range(2):
            assert {child_a[index], child_b[index]} == {parent_a[index], parent_b[index]}

    def test_two_point_crossover_preserves_structure(self):
        rng = random.Random(1)
        parent_a = Chromosome(genes=[Gene(0, 0, i) for i in range(6)])
        parent_b = Chromosome(genes=[Gene(1, 1, i) for i in range(6)])
        child_a, child_b = two_point_crossover(parent_a, parent_b, rng=rng)
        for index in range(6):
            assert {child_a[index], child_b[index]} == {parent_a[index], parent_b[index]}

    def test_crossover_rejects_mismatched_lengths(self):
        with pytest.raises(ValueError):
            uniform_crossover(
                Chromosome(genes=[GENES[0]]), Chromosome(genes=list(GENES)), rng=random.Random(0)
            )

    def test_swap_placements_is_a_swap(self):
        chromosome = Chromosome(genes=list(GENES))
        swapped = swap_placements(chromosome, 0, 1)
        assert swapped[0] == chromosome[1] and swapped[1] == chromosome[0]
        assert chromosome[0] == GENES[0]                 # input untouched

    def test_tournament_prefers_the_better_key(self):
        population = [Chromosome(genes=[GENES[0]]), Chromosome(genes=[GENES[1]])]
        rng = random.Random(0)
        winners = {id(tournament(population, KEYS, k=2, rng=rng)) for _ in range(50)}
        assert winners == {id(population[0])}            # the feasible candidate always wins

    def test_tournament_validates_input(self):
        with pytest.raises(ValueError):
            tournament([], [], k=2, rng=random.Random(0))


class TestFitnessHelpers:
    def test_penalty_total_uses_instance_weights(self):
        penalty = Penalty(time=1, room=2, distribution=3, student=4)
        assert penalty.total(Weights(time=4, room=1, distribution=15, student=5)) == 4 + 2 + 45 + 20

    def test_penalty_addition(self):
        total = Penalty(time=1) + Penalty(room=2)
        assert (total.time, total.room) == (1, 2)

    def test_weights_from_instance(self, tiny_problem):
        weights = Weights.from_instance(tiny_problem)
        assert (weights.time, weights.room, weights.distribution, weights.student) == (4, 1, 15, 5)

    def test_weights_from_instance_requires_optimization(self):
        with pytest.raises(TypeError):
            Weights.from_instance(object())

    def test_lexicographic_key_orders_feasibility_first(self):
        feasible = Evaluation(0, Penalty(time=100), cost=100.0, penalised_cost=100.0)
        infeasible = Evaluation(1, Penalty(time=0), cost=0.0, penalised_cost=0.0)
        assert lexicographic_key(feasible) < lexicographic_key(infeasible)
        assert feasible.feasible and not infeasible.feasible

    def test_room_penalty(self):
        assert room_penalty(GENES[0], class_size=30, room_capacity=40) == 10.0
        with pytest.raises(ValueError):
            room_penalty(GENES[0], class_size=50, room_capacity=40)


class TestViolations:
    def test_kind_is_validated(self):
        with pytest.raises(ValueError):
            Violation(kind="not-a-kind", sections=(0,))

    def test_sections_are_required(self):
        with pytest.raises(ValueError):
            Violation(kind="room", sections=())

    def test_counts_per_section(self):
        violations = [Violation("room", (0, 1)), Violation("load", (1,))]
        assert violations_by_section(violations) == {0: 1, 1: 2}


class TestParams:
    def test_defaults_validate(self):
        params = Params()
        assert params.population_size == 120 and params.elitism == 2
        assert sum(params.crossover_mix) == pytest.approx(1.0)

    @pytest.mark.parametrize(
        "kwargs",
        [
            {"population_size": 0},
            {"elitism": 120},
            {"crossover_mix": (0.5, 0.5, 0.5)},
            {"lns_fraction": 0.0},
        ],
    )
    def test_invalid_parameters_are_rejected(self, kwargs):
        with pytest.raises(ValueError):
            Params(**kwargs)


@pytest.mark.parametrize(
    "call",
    [
        pytest.param(lambda: precompute_domains(object()), id="precompute_domains"),
        pytest.param(lambda: initialise(object(), 10), id="initialise"),
        pytest.param(lambda: decode(Chromosome(genes=[GENES[0]]), object()), id="decode"),
        pytest.param(lambda: repair(Chromosome(genes=[GENES[0]]), object(), Domain()), id="repair"),
        pytest.param(
            lambda: evaluate(Chromosome(genes=[GENES[0]]), object(), Weights()), id="evaluate"
        ),
        pytest.param(
            lambda: mutate(Chromosome(genes=[GENES[0]]), Domain(), rng=random.Random(0)), id="mutate"
        ),

        pytest.param(
            lambda: block_crossover(
                Chromosome(genes=[GENES[0]]), Chromosome(genes=[GENES[1]]), rng=random.Random(0)
            ),
            id="block_crossover",
        ),
        pytest.param(lambda: time_penalty(GENES[0]), id="time_penalty"),
        pytest.param(lambda: genetic_algorithm(object(), Params()), id="genetic_algorithm"),
        pytest.param(
            lambda: fix_and_optimise(Chromosome(genes=[GENES[0]]), object()), id="fix_and_optimise"
        ),
    ],
)
def test_documented_stubs_are_not_implemented_yet(call):
    """Every stub must stay a stub until milestone M3 lands (see docs/05-roadmap.md)."""
    with pytest.raises(NotImplementedError):
        call()

