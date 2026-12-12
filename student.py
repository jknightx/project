class Student:

    def __init__(self, student_id, name, major):
        self.student_id = student_id
        self.name = name
        self.major = major

    def get_student_id(self):
        return self.student_id

    def get_name(self):
        return self.name

    def get_major(self):
        return self.major

    def __str__(self):
        return f"StudentID: {self.student_id}, Name: {self.name}, Major: {self.major}"