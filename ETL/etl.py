
from pathlib import Path
# import sys

source_path = Path('.').absolute().parent.as_posix()
# sys.path.insert(0,source_path)

from custom_schedule.schedule import Schedule
from custom_schedule.course import Course
from custom_schedule.section import Section

from ETL.problem import parse_problem_instance, count_slots
import numpy as np
from math import ceil
import random

def transform_problem_instance(xml_file_path, seed: int = 123):

    random.seed(seed)
    np.random.seed(seed)
    
    output_instance = parse_problem_instance(xml_file_path=xml_file_path)

    ## Need to load j_instructors, l_sections and k_timeslots
    # variable enconding for class: len(l_sections) == n_courses && len(c_i.sections) = l_sections[i]
    l_sections = [len([section for config in course.configs for subpart in config.subparts for section in subpart.classes]) for course in output_instance.courses]

    ## need to create actual sections and evaluate total credit sum. We then evaluate 1.05 and 1.2 of this sum, and get FT/PT
    # Create a list of Course objects
    # Each Course is assigned an ID from 0 to (number of sections - 1)
    courses = [Course(c) for c in range(len(l_sections))]

    # Create a list of Section objects
    # Each Section is associated with a Course and a specific section index
    # The number of sections for each Course is determined by l_sections
    sections = [Section(l, c) for (c, k) in zip(courses, l_sections) for l in range(k)]


    faculty_stress_ratio = round(np.random.uniform(1.05,1.25),4)
    total_credits = faculty_stress_ratio*sum([sec.course.credit_units for sec in sections]) 
    # part_time_ratio = round(uniform(0.5,1.1),4)

    total_faculty = ceil(total_credits/9)+1 # bc instructor.max_units is set at that value atm. Different for several types of instructors.


    output_schedule = Schedule(total_faculty,
                            [count_slots(room=room,slots_per_day=output_instance.slots_per_day) for room in output_instance.rooms], 
                            raw_sections = sections)
    return output_schedule, output_instance