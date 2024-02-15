
import xml.etree.ElementTree as ET
from typing import List




class Optimization: 
    ### Optimizatio Weights: These are the weights on the total penalty of assigned times, assigned rooms, violated soft distribution constraints, and the number of student conflicts.
    def __init__(self, time_weight, room_weight, distribution_weight, student_weight):
        self.time_weight = time_weight
        self.room_weight = room_weight
        self.distribution_weight = distribution_weight
        self.student_weight = student_weight

class Room:
    def __init__(self, room_id, capacity):
        self.room_id = room_id
        self.capacity = capacity
        self.travel_times = {}  # Dictionary to store travel times from this room to other rooms 'target_room_id: ETA' in number of slots
        self.unavailable_times = []  # List to store unavailable times

    def add_travel_time(self, target_room, travel_value):
        self.travel_times[target_room] = travel_value

    def add_unavailable_time(self, days, start, length, weeks):
        # E.g: <!-- not available on Mondays and Tuesdays betwen 8:30 - 10:30, all weeks -->
        # <unavailable days="110000" start="102" length="24" weeks="1111111111111"/> 
        self.unavailable_times.append({
            'days': days,
            'start': start,
            'length': length,
            'weeks': weeks
        })

class Subpart:
    def __init__(self, subpart_id):
        self.subpart_id = subpart_id
        self.classes = []

    def add_class(self, class_id, limit, parent=None): # different groups of a subpart of a config from a course
        self.classes.append({
            'class_id': class_id,
            'limit': limit,
            'parent': parent
        })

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
        self.optimization = None
        self.rooms = []
        self.courses = []
        self.distributions = []
        self.students = []


# Updated parse_problem_instance function
def parse_problem_instancev4(xml_file_path):
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    # Parse optimization weights
    optimization_element = root.find('optimization')
    time_weight = int(optimization_element.attrib['time'])
    room_weight = int(optimization_element.attrib['room'])
    distribution_weight = int(optimization_element.attrib['distribution'])
    student_weight = int(optimization_element.attrib['student'])

    optimization_weights = OptimizationWeights(time_weight, room_weight, distribution_weight, student_weight)
    problem.optimization = optimization_weights

    # Parse other elements such as rooms, courses, distributions, students
    # You need to implement parsing logic for each element based on your XML structure

    problem = Problem(
        name=root.attrib['name'],
        nr_days=int(root.attrib['nrDays']),
        nr_weeks=int(root.attrib['nrWeeks']),
        slots_per_day=int(root.attrib['slotsPerDay'])
    )

    return problem



# Updated parse_problem_instance function
def parse_problem_instancev1(xml_file_path):
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    problem = Problem(
        name=root.attrib['name'],
        nr_days=int(root.attrib['nrDays']),
        nr_weeks=int(root.attrib['nrWeeks']),
        slots_per_day=int(root.attrib['slotsPerDay'])
    )

    # Parse rooms
    rooms_element = root.find('rooms')
    for room_element in rooms_element.findall('room'):
        room_id = int(room_element.attrib['id'])
        capacity = int(room_element.attrib['capacity'])

        room = Room(room_id, capacity)

        # Parse travel times
        for travel_element in room_element.findall('travel'):
            target_room = int(travel_element.attrib['room'])
            travel_value = int(travel_element.attrib['value'])
            room.add_travel_time(target_room, travel_value)

        # Parse unavailable times
        for unavailable_element in room_element.findall('unavailable'):
            days = unavailable_element.attrib['days']
            start = int(unavailable_element.attrib['start'])
            length = int(unavailable_element.attrib['length'])
            weeks = unavailable_element.attrib['weeks']

            room.add_unavailable_time(days, start, length, weeks)

        problem.rooms.append(room)

    # Parse other elements such as optimization, courses, distributions, students
    # You need to implement parsing logic for each element based on your XML structure

    return problem


# Updated parse_problem_instance function
def parse_problem_instancev2(xml_file_path):
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    problem = Problem(
        name=root.attrib['name'],
        nr_days=int(root.attrib['nrDays']),
        nr_weeks=int(root.attrib['nrWeeks']),
        slots_per_day=int(root.attrib['slotsPerDay'])
    )

    # Parse courses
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

                # Parse classes within the subpart
                for class_element in subpart_element.findall('class'):
                    class_id = class_element.attrib['id']
                    limit = int(class_element.attrib['limit'])
                    parent = class_element.attrib.get('parent')
                    subpart.add_class(class_id, limit, parent)

                config.add_subpart(subpart)

            course.add_config(config)

        problem.courses.append(course)

    # Parse other elements such as optimization, rooms, distributions, students
    # You need to implement parsing logic for each element based on your XML structure

    return problem

def parse_problem_instancev3(xml_file_path):
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    problem = Problem(
        name=root.attrib['name'],
        nr_days=int(root.attrib['nrDays']),
        nr_weeks=int(root.attrib['nrWeeks']),
        slots_per_day=int(root.attrib['slotsPerDay'])
    )

    # Parse students
    students_element = root.find('students')
    for student_element in students_element.findall('student'):
        student_id = int(student_element.attrib['id'])
        student = Student(student_id)

        # Parse courses for each student
        for course_element in student_element.findall('course'):
            course_id = course_element.attrib['id']
            student.add_course(course_id)

        problem.students.append(student)

    # Parse other elements such as optimization, rooms, courses, distributions
    # You need to implement parsing logic for each element based on your XML structure

    return problem



