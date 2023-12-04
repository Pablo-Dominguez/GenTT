
from custom_schedule.custom_schedule.classroom import Classroom


class TimeSlot: # each classroom have some
    def __init__(self, timeslot_index: int, classroom: Classroom):
        self.classroom = classroom
        self.timeslot_id = f"{self.classroom.classroom_id}_{timeslot_index}"

# TimeSlots availability can be expressed as a list of length equal to the number of different classrooms considered, with an int in each position indicating how many timeslots are available for the classroom of that index.