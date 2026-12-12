import sqlite3
import pickle
import datetime
import os

from registration_database import RegistrationDatabase
from data_loader import DataLoader
from enrollment import Enrollment

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, 'data', 'students.dat')
COURSES_FILE = os.path.join(BASE_DIR, 'data', 'courses.dat')
DATABASE_NAME = os.path.join(BASE_DIR, 'registration.db')

DATABASE_NAME = 'registration.db'
STUDENTS_FILE = 'students.dat'
COURSES_FILE = 'courses.dat'


def main():
    db = RegistrationDatabase(DATABASE_NAME)
    loader = DataLoader(db)

    load_students(loader, db)
    load_courses(loader, db)

    while True:
        display_menu()
        choice = read_int('Enter your choice: ')

        if choice == 1:
            enroll_student(db)
        elif choice == 2:
            view_all_students(db)
        elif choice == 3:
            view_all_courses(db)
        elif choice == 4:
            view_all_enrollments(db)
        elif choice == 5:
            view_students_in_course(db)
        elif choice == 6:
            view_courses_for_student(db)
        elif choice == 7:
            break
        else:
            print('Invalid choice. Please enter a number from 1 to 7.')

    db.close()
    print('Goodbye!')



def display_menu():
    print()
    print('===== College Registration System =====')
    print('1. Enroll a student in a course')
    print('2. View all students')
    print('3. View all courses')
    print('4. View all enrollments')
    print('5. View students in a course')
    print('6. View courses for a student')
    print('7. Exit')


def read_int(prompt):
   
    try:
        return int(input(prompt))
    except ValueError:
        return None


def load_students(loader, db):
    try:
        inserted, updated = loader.load_students(STUDENTS_FILE)
        print(f'Students loaded: {inserted} added, {updated} updated.')
    except FileNotFoundError:
        print(f'Error: could not find {STUDENTS_FILE}.')
    except pickle.UnpicklingError:
        print(f'Error: {STUDENTS_FILE} is not a valid data file.')
    except sqlite3.Error as e:
        db.rollback()
        print(f'Database error while loading students: {e}')



def load_courses(loader, db):
    try:
        inserted, updated = loader.load_courses(COURSES_FILE)
        print(f'Courses loaded: {inserted} added, {updated} updated.')
    except FileNotFoundError:
        print(f'Error: could not find {COURSES_FILE}.')
    except pickle.UnpicklingError:
        print(f'Error: {COURSES_FILE} is not a valid data file.')
    except sqlite3.Error as e:
        db.rollback()
        print(f'Database error while loading courses: {e}')


def enroll_student(db):
    view_all_students(db)
    view_all_courses(db)

    student_id = read_int('Enter StudentID: ')
    course_id = read_int('Enter CourseID: ')

    if student_id is None or course_id is None:
        print('Invalid input. IDs must be whole numbers.')
        return
    if not db.student_exists(student_id):
        print(f'No student with ID {student_id}.')
        return
    if not db.course_exists(course_id):
        print(f'No course with ID {course_id}.')
        return

    enrollment = Enrollment(student_id, course_id, str(datetime.date.today()))
    try:
        db.add_enrollment(enrollment)
        print('Enrollment successful.')
    except sqlite3.IntegrityError:
        db.rollback()
        print('Enrollment failed: that student is already enrolled in that course.')
    except sqlite3.Error as e:
        db.rollback()
        print(f'Database error: {e}')


def view_all_students(db):
    print('\n--- Students ---')
    for student in db.get_all_students():
        print(student)


def view_all_courses(db):
    print('\n--- Courses ---')
    for course in db.get_all_courses():
        print(course)


def view_all_enrollments(db):
    print('\n--- Enrollments ---')
    enrollments = db.get_all_enrollments()
    if not enrollments:
        print('No enrollments yet.')
    for student_name, course_title in enrollments:
        print(f'Student: {student_name}   Course: {course_title}')


def view_students_in_course(db):
    view_all_courses(db)
    course_id = read_int('Enter CourseID: ')
    if course_id is None:
        print('Invalid input. ID must be a whole number.')
        return

    title, names = db.get_students_in_course(course_id)
    if title is None:
        print(f'No course with ID {course_id}.')
    elif not names:
        print(f'No students are enrolled in {title}.')
    else:
        print(f'\nStudents enrolled in {title}:')
        for name in names:
            print(f'  {name}')


def view_courses_for_student(db):
    view_all_students(db)
    student_id = read_int('Enter StudentID: ')
    if student_id is None:
        print('Invalid input. ID must be a whole number.')
        return

    name, titles = db.get_courses_for_student(student_id)
    if name is None:
        print(f'No student with ID {student_id}.')
    elif not titles:
        print(f'{name} is not enrolled in any courses.')
    else:
        print(f'\nCourses for {name}:')
        for title in titles:
            print(f'  {title}')


# Execute the main function.
if __name__ == '__main__':
    main()