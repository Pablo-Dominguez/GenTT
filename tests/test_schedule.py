"""Tests for the domain model in ``custom_schedule`` (``Schedule``, ``Course``, ``Section``…).

The prototype's classes are small; these tests document their actual behaviour — including the
quirks that make the ETL hard to reason about (global ``random`` seeding, synthetic uuids).
"""
from __future__ import annotations

import random

from custom_schedule.classroom import Classroom
from custom_schedule.course import Course
from custom_schedule.instructor import Instructor
from custom_schedule.schedule import Schedule
from custom_schedule.section import Section
from custom_schedule.timeslot import TimeSlot

UUID_HEX_LENGTH = 32


class TestPrimitives:
    def test_instructor(self):
        assert Instructor(7).instructor_id == 7
        assert Instructor(7).max_units == 9
        assert Instructor(7, max_units=6).max_units == 6

    def test_course_defaults_to_three_or_five_credit_units(self):
        random.seed(0)
        assert {Course(c).credit_units for c in range(50)} <= {3, 5}

    def test_course_explicit_credit_units(self):
        assert Course(0, credit_units=4).credit_units == 4

    def test_section_id_composition(self):
        section = Section(section_id=2, course=Course(3, credit_units=3))
        assert section.section_id == "3_2"
        assert section.course.course_id == 3

    def test_timeslot_id_composition(self):
        timeslot = TimeSlot(timeslot_index=5, classroom=Classroom(1))
        assert timeslot.timeslot_id == "1_5"
        assert timeslot.classroom.classroom_id == 1


class TestScheduleConstruction:
    def test_synthetic_construction(self):
        schedule = Schedule(3, [2, 2], [1, 1], seed=210)
        assert len(schedule.instructors) == 3
        assert len(schedule.classrooms) == 2
        assert len(schedule.timeslots) == 4          # 2 slots for each of the 2 classrooms
        assert len(schedule.courses) == 2
        assert len(schedule.sections) == 2
        assert schedule.seed == 210

    def test_timeslot_ids_are_unique(self):
        schedule = Schedule(2, [3, 3, 3], [1], seed=1)
        ids = [timeslot.timeslot_id for timeslot in schedule.timeslots]
        assert len(ids) == len(set(ids)) == 9

    def test_uuid_is_stable_for_a_given_seed(self):
        first = Schedule(2, [1], [1], seed=123).uuid
        second = Schedule(2, [1], [1], seed=123).uuid
        assert first == second
        assert len(first) == UUID_HEX_LENGTH
        assert int(first, 16) >= 0

    def test_uuid_changes_with_the_seed(self):
        assert Schedule(2, [1], [1], seed=1).uuid != Schedule(2, [1], [1], seed=2).uuid

    def test_construction_with_raw_sections(self):
        courses = [Course(0, credit_units=3), Course(1, credit_units=5)]
        sections = [Section(0, courses[0]), Section(1, courses[0]), Section(0, courses[1])]
        schedule = Schedule(4, [1, 1], raw_sections=sections)
        assert schedule.sections is sections
        assert {course.course_id for course in schedule.courses} == {0, 1}

    def test_seeding_is_global_and_documented(self):
        """``Schedule`` reseeds the global ``random`` module — a documented side effect.

        The consequence is that the *order* of instance construction matters for anything else
        that draws from ``random``; the ETL relies on this to be reproducible.
        """
        random.seed(999)
        Schedule(2, [1], [1], seed=42)
        first = random.random()
        random.seed(999)
        Schedule(2, [1], [1], seed=42)
        assert random.random() == first
