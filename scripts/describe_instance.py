#!/usr/bin/env python3
"""Describe an ITC2019 XML instance: what the parser sees, and what the ETL derives.

Usage
-----
    python scripts/describe_instance.py ETL/agh-fis-spr17.xml
    python scripts/describe_instance.py ETL/agh-fis-spr17.xml --stage 1   # parser only

Stage 1 needs nothing but the standard library. Stage 2 (the ETL) additionally needs
``numpy``, so it is skipped with a warning when numpy is unavailable.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
# The domain model lives in custom_schedule/custom_schedule, so the *inner* directory has to
# be importable. Installing it (pip install ./custom_schedule) is the supported alternative.
for path in (REPO_ROOT, REPO_ROOT / "custom_schedule"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from ETL.problem import count_slots, parse_problem_instance  # noqa: E402


def describe_stage1(xml_path: Path) -> None:
    problem = parse_problem_instance(xml_file_path=xml_path)
    classes = [
        section
        for course in problem.courses
        for config in course.configs
        for subpart in config.subparts
        for section in subpart.classes.values()
    ]
    sections_per_course = [
        len([s for cfg in course.configs for sp in cfg.subparts for s in sp.classes.values()])
        for course in problem.courses
    ]
    slots_per_room = sorted({count_slots(room=room, slots_per_day=problem.slots_per_day)
                             for room in problem.rooms})

    print(f"== {xml_path} — parsed instance ==")
    print(f"name                          : {problem.name}")
    print(f"days x slots/day x weeks      : {problem.nr_days} x {problem.slots_per_day}"
          f" x {problem.nr_weeks}")
    print(f"rooms                         : {len(problem.rooms)}")
    print(f"  total capacity              : {sum(room.capacity for room in problem.rooms)}")
    print(f"  with unavailable periods    : {sum(1 for room in problem.rooms if room.unavailable_times)}")
    print(f"  travel-time entries         : {sum(len(room.travel_times) for room in problem.rooms)}")
    print(f"  one-hour slots per room     : min {slots_per_room[0]}, max {slots_per_room[-1]}")
    print(f"courses                       : {len(problem.courses)}")
    print(f"  configs                     : {sum(len(course.configs) for course in problem.courses)}")
    print(f"  subparts                    : {sum(len(cfg.subparts) for course in problem.courses for cfg in course.configs)}")
    print(f"  classes (sections)          : {len(classes)}")
    print(f"  sections per course         : min {min(sections_per_course)},"
          f" max {max(sections_per_course)}, sum {sum(sections_per_course)}")
    print(f"  classes with allowed rooms  : {sum(1 for section in classes if section.candidate_rooms)}")
    print(f"  classes with allowed times  : {sum(1 for section in classes if section.available_slots)}")
    print(f"students                      : {len(problem.students)}")
    print(f"  course requests             : {sum(len(student.courses) for student in problem.students)}")
    optimization = problem.optimization
    print("objective weights             : "
          f"time={optimization.time_weight} room={optimization.room_weight} "
          f"distribution={optimization.distribution_weight} student={optimization.student_weight}")


def describe_stage2(xml_path: Path) -> None:
    try:
        from ETL.etl import transform_problem_instance
    except ImportError as error:  # numpy missing, or custom_schedule not importable
        print(f"\n== stage 2 skipped: {error} ==")
        print("   install numpy (python -m pip install -r requirements.txt) and, optionally,")
        print("   pip install ./custom_schedule")
        return

    schedule, _ = transform_problem_instance(xml_file_path=xml_path)
    instructors = len(schedule.instructors)
    timeslots = len(schedule.timeslots)
    sections = len(schedule.sections)
    trimmed = int(0.8 * timeslots) if sections >= timeslots else sections
    print("\n== derived modelling instance ==")
    print(f"instructors J                 : {instructors}")
    print(f"timeslots K                   : {timeslots}")
    print(f"sections L                    : {sections}")
    print(f"sections after overflow rule  : {trimmed}"
          f"{'   <-- model 0 becomes infeasible here' if sections >= timeslots else ''}")
    print(f"model 0 binaries J x K x L    : {instructors * timeslots * trimmed:,}")
    print(f"schedule seed / uuid          : {schedule.seed} / {schedule.uuid}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("instance", type=Path, help="path to an ITC2019 XML instance")
    parser.add_argument("--stage", choices=("1", "2", "all"), default="all",
                        help="which stage(s) to describe (default: all)")
    args = parser.parse_args(argv)

    if not args.instance.is_file():
        parser.error(f"no such file: {args.instance}")

    if args.stage in ("1", "all"):
        describe_stage1(args.instance)
    if args.stage in ("2", "all"):
        describe_stage2(args.instance)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
