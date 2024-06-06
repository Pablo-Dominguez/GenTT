
import xml.etree.ElementTree as ET
from typing import List




class Optimization: 
    ### Optimization Weights: These are the weights on the total penalty of assigned times, assigned rooms, violated soft distribution constraints, and the number of student conflicts.
    def __init__(self, time_weight, room_weight, distribution_weight, student_weight):
        self.time_weight = time_weight
        self.room_weight = room_weight
        self.distribution_weight = distribution_weight
        self.student_weight = student_weight

class TimeSlot:
    def __init__(self, days: str, start: str, length: str, weeks: str, penalty: str = None) -> None:
        self.days = days
        self.start = start
        self.length = length
        self.weeks = weeks
        if penalty:
            self.penalty = penalty 

class Room:
    def __init__(self, room_id, capacity=None,penalty = None):
        self.room_id = room_id
        self.capacity = capacity
        if penalty:
            self.penalty = penalty
        self.travel_times = {}  # Dictionary to store travel times from this room to other rooms 'target_room_id: ETA' in number of slots
        self.unavailable_times = []  # List to store unavailable times

    def add_travel_time(self, target_room, travel_value):
        self.travel_times[target_room] = travel_value

    def add_unavailable_time(self, days, start, length, weeks):
        # E.g: <!-- not available on Mondays and Tuesdays betwen 8:30 - 10:30, every week of the semester -->
        # <unavailable days="110000" start="102" length="24" weeks="1111111111111"/> 
        self.unavailable_times.append({
            'days': days,
            'start': start,
            'length': length,
            'weeks': weeks
        })

class Class:
    def __init__(self,class_id:str,limit:str, parent:str=None) -> None:
        self.id = class_id
        self.limit = limit
        if parent:
            self.parent = parent
        
        self.available_slots = []
        self.candidate_rooms = {}
    
    def add_room(self, room: Room):
        self.candidate_rooms[room.room_id] = room
    
    def add_slot(self,timeslot: TimeSlot):
        self.available_slots.append(timeslot)



class Subpart:
    def __init__(self, subpart_id):
        self.subpart_id = subpart_id
        self.classes = {}

    def add_class(self, section: Class): # different groups of a subpart of a config from a course
        self.classes[section.id] = section # classes can also have a time children, with a length parameter. need to check

class Config:
    def __init__(self, config_id):
        self.config_id = config_id
        self.subparts = []

    def add_subpart(self, subpart: Subpart):
        self.subparts.append(subpart)

class Course:
    def __init__(self, course_id):
        self.course_id = course_id
        self.configs = []

    def add_config(self, config: Config):
        self.configs.append(config)


# class Distribution:
#     def __init__(self, ...):  # You need to fill in the attributes based on your actual data
        # Add attributes based on your XML structure

class Student:
    def __init__(self, student_id):
        self.student_id = student_id
        self.courses = []

    def add_course(self, course_id):
        self.courses.append(course_id)

class Problem:
    def __init__(self, name, nr_days, nr_weeks, slots_per_day,
                 optimization: Optimization, rooms: List[Room], courses: List[Course], students: List[Student]): #, distributions
        self.name = name # instance ID
        self.nr_days = nr_days
        self.nr_weeks = nr_weeks
        self.slots_per_day = slots_per_day
        self.optimization = optimization
        self.rooms = rooms
        self.courses = courses
        # self.distributions = []
        self.students = students


# Updated parse_problem_instance function
def parse_problem_instance(xml_file_path):
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    # Parse optimization weights
    optimization_element = root.find('optimization')
    time_weight = int(optimization_element.attrib['time'])
    room_weight = int(optimization_element.attrib['room'])
    distribution_weight = int(optimization_element.attrib['distribution'])
    student_weight = int(optimization_element.attrib['student'])

    optimization_weights = Optimization(time_weight, room_weight, distribution_weight, student_weight)

    # Parse rooms
    rooms_list = []
    rooms_element = root.find('rooms')
    
    for room_element in rooms_element.findall('room'):
        room_id = int(room_element.attrib['id'])
        capacity = int(room_element.attrib['capacity'])

        room = Room(room_id, capacity)

        # Parse travel times -- this fucking needs to be a matrix
        for travel_element in room_element.findall('travel'):
            target_room = int(travel_element.attrib['room'])
            travel_value = int(travel_element.attrib['value'])
            room.add_travel_time(target_room, travel_value)

        # Parse unavailable times -- this does not
        for unavailable_element in room_element.findall('unavailable'):
            days = unavailable_element.attrib['days']
            start = int(unavailable_element.attrib['start'])
            length = int(unavailable_element.attrib['length'])
            weeks = unavailable_element.attrib['weeks']

            room.add_unavailable_time(days, start, length, weeks)
        rooms_list.append(room)

    # Parse courses
    courses_list = []
    courses_element = root.find('courses')
    for course_element in courses_element.findall('course'):
        course_id = course_element.attrib['id']
        course = Course(course_id)

        # Parse configs
        for config_element in course_element.findall('config'):
            config_id = config_element.attrib['id']
            config = Config(config_id)

            # Parse subparts
            for subpart_element in config_element.findall('subpart'):
                subpart_id = subpart_element.attrib['id']
                subpart = Subpart(subpart_id)

                # Parse classes within the subpart -- nowhere close, need to fix this part
                for class_element in subpart_element.findall('class'):
                    class_id = class_element.attrib['id']
                    limit = int(class_element.attrib['limit'])
                    parent = class_element.attrib['parent'] if 'parent' in class_element.attrib else None
                    section = Class(class_id=class_id, limit=limit,parent=parent)
                    for assg_room in class_element.findall('room'):
                        adding_room = Room(room_id=assg_room.attrib['id'])
                        section.add_room(room=adding_room)
                    for assg_ts in class_element.findall('time'):
                        adding_ts = TimeSlot(days=assg_ts.attrib['days'],
                                             start = assg_ts.attrib['start'],
                                             length = assg_ts.attrib['length'],
                                             weeks = assg_ts.attrib['weeks'])
                        section.add_slot(timeslot=adding_ts)


                    subpart.add_class(section=section)

                config.add_subpart(subpart)

            course.add_config(config)
            
        courses_list.append(course)
    
    # print(len(courses_list))
    ## Dist missing -- need?? no!!
    
    # Parse Students
    students_list = []
    students_element = root.find('students')
    for student_element in students_element.findall('student'):
        student_id = int(student_element.attrib['id'])
        student = Student(student_id)

        # Parse courses for each student
        for course_element in student_element.findall('course'):
            course_id = course_element.attrib['id']
            student.add_course(course_id)

        students_list.append(student)
        
    # You need to implement parsing logic for each element based on your XML structure

    problem = Problem(
        name=root.attrib['name'],
        nr_days=int(root.attrib['nrDays']),
        nr_weeks=int(root.attrib['nrWeeks']),
        slots_per_day=int(root.attrib['slotsPerDay']),
        optimization = optimization_weights,
        rooms = rooms_list,
        courses = courses_list,
        # distributions = 
        students = students_list,
    )

    return problem


def count_slots(room: Room, slots_per_day: int):

    n_slots = [(slots_per_day - sum([x['length'] for x in room.unavailable_times if x['days'][k]=='1']))//12 for k in range(7)] # one hour long slots
    
    
    return max(n_slots)