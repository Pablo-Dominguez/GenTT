
import random

class Course:
    def __init__(self, course_id: int, credit_units: int=None, seed: int=210): 

        # set seed
        # self.seed = seed
        # random.seed(self.seed)

        # set attributes
        self.credit_units = random.choices([3,5], weights=[7,3])[0] if credit_units is None else credit_units #[choices],[splits]
        self.course_id = course_id