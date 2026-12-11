"""Tests for the ITC2019 XML parser (``ETL/problem.py``).

These are the tests the prototype never had: they pin down what the parser is expected to
extract, on a fixture small enough to read, plus a smoke test on the bundled real instance.
"""
from __future__ import annotations

import pytest

from ETL.problem import Room, count_slots, parse_problem_instance


def _classes(problem):
    return [
        section
        for course in problem.courses
        for config in course.configs
        for subpart in config.subparts
        for section in subpart.classes.values()
    ]


class TestTinyInstance:
    def test_header(self, tiny_problem):
        assert tiny_problem.name == "tiny"
        assert tiny_problem.nr_days == 5
        assert tiny_problem.slots_per_day == 48
        assert tiny_problem.nr_weeks == 2

    def test_optimization_weights(self, tiny_problem):
        optimization = tiny_problem.optimization
        assert (optimization.time_weight, optimization.room_weight,
                optimization.distribution_weight, optimization.student_weight) == (4, 1, 15, 5)

    def test_rooms(self, tiny_problem):
        assert [room.room_id for room in tiny_problem.rooms] == [1, 2]
        first, second = tiny_problem.rooms
        assert first.capacity == 40
        assert second.capacity == 80

    def test_room_unavailability(self, tiny_problem):
        first, second = tiny_problem.rooms
        assert first.unavailable_times == [
            {"days": "1000000", "start": 0, "length": 12, "weeks": "11"}
        ]
        assert second.unavailable_times == []

    def test_course_structure(self, tiny_problem):
        assert [course.course_id for course in tiny_problem.courses] == ["c1", "c2"]
        for course in tiny_problem.courses:
            assert len(course.configs) == 1
            for config in course.configs:
                assert len(config.subparts) == 1

    def test_classes(self, tiny_problem):
        classes = _classes(tiny_problem)
        assert len(classes) == 3
        first = classes[0]
        assert first.id == "c1-1-1-1"
        assert first.limit == 30
        # allowed room and allowed time are both declared
        # NB: candidate rooms keep the *string* id from the XML attribute, unlike
        # Problem.rooms which use ints — see test_candidate_room_ids_are_strings
        assert list(first.candidate_rooms) == ["1"]
        assert len(first.available_slots) == 1
        slot = first.available_slots[0]
        assert (slot.days, slot.start, slot.length, slot.weeks) == ("0100000", "12", "12", "11")
        # classes without declarations get empty candidate sets
        assert classes[1].candidate_rooms == {}
        assert classes[1].available_slots == []

    def test_candidate_room_ids_are_strings(self, tiny_problem):
        """Known inconsistency: ``<class><room id="1"/>`` is stored as ``"1"``, ``<room id="1">`` as ``1``.

        Any model that joins the two must cast; documented in docs/06-limitations.md §6.3.
        """
        class_room = next(iter(_classes(tiny_problem)[0].candidate_rooms.values()))
        assert class_room.room_id == "1"
        assert tiny_problem.rooms[0].room_id == 1
        assert class_room.capacity is None

    def test_parent_attribute_is_optional(self, tiny_problem):
        first, second, third = _classes(tiny_problem)
        assert getattr(third, "parent", None) == "c2-1-1-1"
        assert getattr(first, "parent", None) is None

    def test_students(self, tiny_problem):
        assert [student.student_id for student in tiny_problem.students] == [1, 2]
        assert tiny_problem.students[0].courses == ["c1", "c2"]
        assert tiny_problem.students[1].courses == ["c2"]

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            parse_problem_instance(xml_file_path=tmp_path / "does-not-exist.xml")


class TestCountSlots:
    """``count_slots`` is the ETL's notion of room capacity in one-hour blocks."""

    def test_room_without_unavailability(self):
        room = Room(room_id=1, capacity=50)
        assert count_slots(room=room, slots_per_day=48) == 4      # 48 // 12

    def test_room_with_one_blocked_day_uses_least_obstructed_day(self):
        room = Room(room_id=1, capacity=50)
        room.add_unavailable_time(days="1000000", start=0, length=24, weeks="11")
        # day 0 loses 2 one-hour blocks (24 // 12); the other six days are untouched, and
        # count_slots keeps the best day.
        assert count_slots(room=room, slots_per_day=48) == 48 // 12

    def test_fully_blocked_room(self):
        room = Room(room_id=1, capacity=50)
        room.add_unavailable_time(days="1111111", start=0, length=48, weeks="11")
        assert count_slots(room=room, slots_per_day=48) == 0


class TestBundledInstance:
    """Smoke test on the real ITC2019 instance that ships with the repository."""

    def test_scale(self, bundled_problem):
        classes = _classes(bundled_problem)
        assert bundled_problem.name == "agh-fis-spr17"
        assert (bundled_problem.nr_days, bundled_problem.slots_per_day,
                bundled_problem.nr_weeks) == (7, 288, 16)
        assert len(bundled_problem.rooms) == 80
        assert len(bundled_problem.courses) == 340
        assert len(classes) == 1239
        assert len(bundled_problem.students) == 1641

    def test_weights_and_requests(self, bundled_problem):
        optimization = bundled_problem.optimization
        assert (optimization.time_weight, optimization.room_weight,
                optimization.distribution_weight, optimization.student_weight) == (4, 1, 15, 5)
        assert sum(len(student.courses) for student in bundled_problem.students) == 13415
