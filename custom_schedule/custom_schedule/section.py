
from custom_schedule.course import Course

class Section:
    def __init__(self, section_id: int, course: Course):
        self.course = course
        self.section_id = f"{course.course_id}_{section_id}"

# Ídem expression for Sections and Courses. We would consider a list of length the number of different courses considered, having the number of sections for each course in it.