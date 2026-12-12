import sqlite3

from student import Student
from course import Course


class RegistrationDatabase:
    """Handles all SQLite operations for the College Registration System."""

    def __init__(self, db_name='registration.db'):
        self.__conn = sqlite3.connect(db_name)
        self.__conn.execute('PRAGMA foreign_keys = ON')
        self.__cur = self.__conn.cursor()
        self.__create_tables()

    def __create_tables(self):
        # PRIMARY KEY 
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Students (
                StudentID INTEGER PRIMARY KEY,
                Name      TEXT NOT NULL,
                Major     TEXT NOT NULL
            )''')

        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Courses (
                CourseID   INTEGER PRIMARY KEY,
                Title      TEXT NOT NULL,
                Department TEXT NOT NULL,
                Credits    INTEGER NOT NULL
            )''')

        # Two FOREIGN KEYs link each enrollment to a real student and course.
        # UNIQUE(StudentID, CourseID) blocks enrolling in the same course twice.
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Enrollments (
                EnrollmentID INTEGER PRIMARY KEY AUTOINCREMENT,
                StudentID    INTEGER NOT NULL,
                CourseID     INTEGER NOT NULL,
                EnrollDate   TEXT NOT NULL,
                UNIQUE (StudentID, CourseID),
                FOREIGN KEY (StudentID) REFERENCES Students (StudentID),
                FOREIGN KEY (CourseID)  REFERENCES Courses (CourseID)
            )''')
        self.__conn.commit()

    # ---------------- Students ----------------

    def add_student(self, student):
        self.__cur.execute(
            'INSERT INTO Students (StudentID, Name, Major) VALUES (?, ?, ?)',
            (student.get_student_id(), student.get_name(), student.get_major()))

    def update_student(self, student):
        self.__cur.execute(
            'UPDATE Students SET Name = ?, Major = ? WHERE StudentID = ?',
            (student.get_name(), student.get_major(), student.get_student_id()))

    def student_exists(self, student_id):
        self.__cur.execute(
            'SELECT 1 FROM Students WHERE StudentID = ?', (student_id,))
        return self.__cur.fetchone() is not None

    def get_all_students(self):
        self.__cur.execute(
            'SELECT StudentID, Name, Major FROM Students ORDER BY StudentID')
        return [Student(row[0], row[1], row[2]) for row in self.__cur.fetchall()]

    # ---------------- Courses ----------------

    def add_course(self, course):
        self.__cur.execute(
            'INSERT INTO Courses (CourseID, Title, Department, Credits) '
            'VALUES (?, ?, ?, ?)',
            (course.get_course_id(), course.get_title(),
             course.get_department(), course.get_credits()))

    def update_course(self, course):
        self.__cur.execute(
            'UPDATE Courses SET Title = ?, Department = ?, Credits = ? '
            'WHERE CourseID = ?',
            (course.get_title(), course.get_department(),
             course.get_credits(), course.get_course_id()))

    def course_exists(self, course_id):
        self.__cur.execute(
            'SELECT 1 FROM Courses WHERE CourseID = ?', (course_id,))
        return self.__cur.fetchone() is not None

    def get_all_courses(self):
        self.__cur.execute(
            'SELECT CourseID, Title, Department, Credits FROM Courses '
            'ORDER BY CourseID')
        return [Course(r[0], r[1], r[2], r[3]) for r in self.__cur.fetchall()]

    # ---------------- Enrollments ----------------

    def add_enrollment(self, enrollment):
        # Not wrapped in try/except here: errors (like IntegrityError for a
        # duplicate) travel up so the client can catch them and roll back.
        self.__cur.execute(
            'INSERT INTO Enrollments (StudentID, CourseID, EnrollDate) '
            'VALUES (?, ?, ?)',
            (enrollment.get_student_id(), enrollment.get_course_id(),
             enrollment.get_enrollment_date()))
        self.__conn.commit()

    def get_all_enrollments(self):
        # JOIN: each enrollment student and course. matched by StudentID and CourseID. ORDER BY EnrollmentID to show in order of enrollment.
        self.__cur.execute('''
            SELECT s.Name, c.Title
            FROM Enrollments e
            JOIN Students s ON e.StudentID = s.StudentID
            JOIN Courses  c ON e.CourseID  = c.CourseID
            ORDER BY e.EnrollmentID''')
        return self.__cur.fetchall()

    def get_students_in_course(self, course_id):
        self.__cur.execute(
            'SELECT Title FROM Courses WHERE CourseID = ?', (course_id,))
        row = self.__cur.fetchone()
        if row is None:
            return (None, [])
        # The WHERE clause connects the two tables (e.StudentID = s.StudentID)
        # and also filters to the one course we want (e.CourseID = ?).
        self.__cur.execute('''
            SELECT s.Name
            FROM Enrollments e, Students s
            WHERE e.StudentID = s.StudentID
              AND e.CourseID = ?
            ORDER BY s.Name''', (course_id,))
        names = [r[0] for r in self.__cur.fetchall()]
        return (row[0], names)

    def get_courses_for_student(self, student_id):
        self.__cur.execute(
            'SELECT Name FROM Students WHERE StudentID = ?', (student_id,))
        row = self.__cur.fetchone()
        if row is None:
            return (None, [])
        self.__cur.execute('''
            SELECT c.Title
            FROM Enrollments e, Courses c
            WHERE e.CourseID = c.CourseID
              AND e.StudentID = ?
            ORDER BY c.Title''', (student_id,))
        titles = [r[0] for r in self.__cur.fetchall()]
        return (row[0], titles)

    # ---------------- Transaction control ----------------

    def commit(self):
        self.__conn.commit()

    def rollback(self):
        self.__conn.rollback()

    def close(self):
        self.__conn.close()