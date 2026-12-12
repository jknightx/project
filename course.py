class Course:
    def __init__(self, course_id, title, department, credits):
        self.course_id = course_id
        self.title = title
        self.department = department
        self.credits = credits

    def get_course_id(self):
        return self.course_id

    def get_title(self):
        return self.title

    def get_department(self):
        return self.department

    def get_credits(self):
        return self.credits

    def __str__(self):
        return f"CourseID: {self.course_id}, Title: {self.title}, Department: {self.department}, Credits: {self.credits}"