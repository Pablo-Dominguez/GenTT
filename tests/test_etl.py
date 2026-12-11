"""Tests for the ETL (``ETL/etl.py``).

The ETL needs ``numpy`` (it seeds ``numpy.random`` and samples the faculty stress factor), so
the whole module skips cleanly when numpy is not installed.
"""
from __future__ import annotations

import pytest

numpy = pytest.importorskip("numpy", reason="the ETL depends on numpy")

from ETL.etl import transform_problem_instance  # noqa: E402


class TestTinyInstance:
    def test_derived_sets(self, tiny_instance_path):
        schedule, problem = transform_problem_instance(tiny_instance_path)
        assert problem.name == "tiny"
        # 3 classes → 3 sections; the random credit units come from the seeded RNG
        assert len(schedule.sections) == 3
        assert len(schedule.courses) == 2
        # one classroom per room; each room fits 48 // 12 = 4 one-hour slots
        assert len(schedule.classrooms) == 2
        assert len(schedule.timeslots) == 8
        # instructors are staffed from the total credit load: ceil(credits / 9) + 1
        total_credits = sum(section.course.credit_units for section in schedule.sections)
        assert 2 <= len(schedule.instructors) <= 4
        assert total_credits in (3 + 3 + 3, 3 + 3 + 5, 3 + 5 + 5, 5 + 5 + 5)

    def test_is_deterministic_for_a_given_seed(self, tiny_instance_path):
        first, _ = transform_problem_instance(tiny_instance_path, seed=7)
        second, _ = transform_problem_instance(tiny_instance_path, seed=7)
        assert len(first.instructors) == len(second.instructors)
        assert first.uuid == second.uuid
        assert [s.course.credit_units for s in first.sections] == [
            s.course.credit_units for s in second.sections
        ]


class TestBundledInstance:
    """The numbers quoted throughout the documentation, asserted."""

    def test_scale(self, bundled_instance_path):
        schedule, problem = transform_problem_instance(bundled_instance_path)
        assert problem.name == "agh-fis-spr17"
        assert len(schedule.instructors) == 569
        assert len(schedule.timeslots) == 1005
        assert len(schedule.sections) == 1239

    def test_overflow_regime(self, bundled_instance_path):
        """Sections outnumber timeslots, which is what triggers model 0's trimming rule."""
        schedule, _ = transform_problem_instance(bundled_instance_path)
        assert len(schedule.sections) > len(schedule.timeslots)
        assert int(0.8 * len(schedule.timeslots)) == 804
