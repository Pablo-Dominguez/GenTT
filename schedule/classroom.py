


class Classroom:
    def __init__(self, classroom_id: int, equipment: str=None, room_type: str=None, size: int=None):
        self.classroom_id = classroom_id
        # unused params
        self.equipment = equipment
        self.room_type = room_type
        self.size = size