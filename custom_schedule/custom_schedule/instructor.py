

class Instructor:
    def __init__(self, instructor_id: int, max_units: int = 9):
        self.instructor_id = instructor_id
        self.max_units = max_units # will be different when considering FT/PT