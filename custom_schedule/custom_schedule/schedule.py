
import random
import uuid
from typing import List
from custom_schedule.instructor import Instructor
from custom_schedule.classroom import Classroom
from custom_schedule.timeslot import TimeSlot
from custom_schedule.course import Course
from custom_schedule.section import Section

class Schedule:
    
    def random_uuid(self):
        return uuid.UUID(bytes=bytes(random.getrandbits(8) for _ in range(16)), version=4).hex
    
    def __init__(self,j_instructors: int,k_timeslots: List[int], l_sections: List[int]=None, seed: int = 210, raw_sections: List[Section]=None):
        
        # set seed
        self.seed = seed
        random.seed(self.seed)
        # Set schedule unique identifier
        self.uuid = self.random_uuid()
        
        # Create a list of Instructor objects
        # Each Instructor is assigned an ID from 0 to (j_instructors - 1)
        self.instructors = [Instructor(j) for j in range(j_instructors)]

        # Create a list of Classroom objects
        # Each Classroom is assigned an ID from 0 to (number of timeslots - 1)
        self.classrooms = [Classroom(c) for c in range(len(k_timeslots))]

        # Create a list of TimeSlot objects
        # Each TimeSlot is associated with a Classroom and a specific time
        # The number of timeslots for each Classroom is determined by k_timeslots
        self.timeslots = [TimeSlot(t,c) for (c, k) in zip(self.classrooms, k_timeslots) for t in range(k)]

        if raw_sections is None:
            # Create a list of Course objects
            # Each Course is assigned an ID from 0 to (number of sections - 1)
            self.courses = [Course(c) for c in range(len(l_sections))]

            # Create a list of Section objects
            # Each Section is associated with a Course and a specific section index
            # The number of sections for each Course is determined by l_sections
            self.sections = [Section(l, c) for (c, k) in zip(self.courses, l_sections) for l in range(k)]
        else: # optionally, can pass it from instantiated classes

            self.sections = raw_sections
            self.courses = list(set([sec.course for sec in self.sections]))

        
