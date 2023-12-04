
import random

class Course:
    def __init__(self, course_id: int, credit_units: int=None): 
        if credit_units is None:
            self.credit_units = random.choices([3,5], weights=[7,3])[0] #[choices],[splits]
        else: 
            self.credit_units = credit_units
        self.course_id = course_id