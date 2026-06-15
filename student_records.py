import csv
import json
import os
from typing import Dict, List

JSON_FILE = 'students.json'
CSV_FILE = 'students.csv'

Student = Dict[str, str]


def load_students() -> List[Student]:
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, 'r', encoding='utf-8') as file:
            return json.load(file)
    if os.path.exists(CSV_FILE):
        return load_students_csv(CSV_FILE)
    return []


def save_students(students: List[Student], *, use_json: bool = True) -> None:
    if use_json:
        with open(JSON_FILE, 'w', encoding='utf-8') as file:
            json.dump(students, file, indent=2)
    else:
        save_students_csv(students, CSV_FILE)


def load_students_csv(path: str) -> List[Student]:
    with open(path, 'r', encoding='utf-8', newline='') as file:
        reader = csv.DictReader(file)
        return [dict(row) for row in reader]


def save_students_csv(students: List[Student], path: str) -> None:
    if not students:
        fieldnames = ['id', 'name', 'age', 'grade']
    else:
        fieldnames = list(students[0].keys())
    with open(path, 'w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(students)


def normalize_student(student: Student) -> Student:
    return {
        'id': student.get('id', '').strip(),
        'name': student.get('name', '').strip(),
        'age': student.get('age', '').strip(),
        'grade': student.get('grade', '').strip(),
    }


def find_student(students: List[Student], student_id: str) -> int:
    for index, student in enumerate(students):
        if student['id'] == student_id:
            return index
    return -1


def prompt_nonempty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print('Input cannot be empty. Please try again.')


def prompt_student_id(students: List[Student], allow_existing: bool = False) -> str:
    while True:
        student_id = prompt_nonempty('Student ID: ')
        existing = find_student(students, student_id) >= 0
        if existing and not allow_existing:
            print('A student with that ID already exists. Use a different ID.')
            continue
        if not existing and allow_existing:
            print('No student found with that ID. Please try again.')
            continue
        return student_id


def print_students(students: List[Student]) -> None:
    if not students:
        print('No student records found.')
        return

    columns = ['id', 'name', 'age', 'grade']
    widths = {col: max(len(col), max((len(str(s.get(col, ''))) for s in students), default=0)) for col in columns}

    header = ' | '.join(col.upper().ljust(widths[col]) for col in columns)
    separator = '-+-'.join('-' * widths[col] for col in columns)
    print(header)
    print(separator)
    for student in students:
        print(' | '.join(str(student.get(col, '')).ljust(widths[col]) for col in columns))
    print(f'({len(students)} record{"s" if len(students) != 1 else ""})')


def add_student(students: List[Student]) -> None:
    print('\nAdd a new student')
    student_id = prompt_student_id(students, allow_existing=False)
    student = {
        'id': student_id,
        'name': prompt_nonempty('Name: '),
        'age': prompt_nonempty('Age: '),
        'grade': prompt_nonempty('Grade: '),
    }
    students.append(normalize_student(student))
    save_students(students)
    print('Student added successfully.')


def update_student(students: List[Student]) -> None:
    if not students:
        print('No records available to update.')
        return
    print('\nUpdate student data')
    student_id = prompt_student_id(students, allow_existing=True)
    index = find_student(students, student_id)
    student = students[index]
    print('Leave a field blank to keep the current value.')
    name = input(f'Name [{student["name"]}]: ').strip() or student['name']
    age = input(f'Age [{student["age"]}]: ').strip() or student['age']
    grade = input(f'Grade [{student["grade"]}]: ').strip() or student['grade']

    students[index] = normalize_student({'id': student_id, 'name': name, 'age': age, 'grade': grade})
    save_students(students)
    print('Student updated successfully.')


def delete_student(students: List[Student]) -> None:
    if not students:
        print('No records available to delete.')
        return
    print('\nDelete a student record')
    student_id = prompt_student_id(students, allow_existing=True)
    index = find_student(students, student_id)
    students.pop(index)
    save_students(students)
    print('Student deleted successfully.')


def export_csv(students: List[Student]) -> None:
    if not students:
        print('No records to export.')
        return
    save_students_csv(students, CSV_FILE)
    print(f'Records exported to {CSV_FILE}.')


def main_menu() -> None:
    students = load_students()
    options = {
        '1': ('List students', lambda: print_students(students)),
        '2': ('Add student', lambda: add_student(students)),
        '3': ('Update student', lambda: update_student(students)),
        '4': ('Delete student', lambda: delete_student(students)),
        '5': ('Export to CSV', lambda: export_csv(students)),
        '6': ('Quit', None),
    }

    while True:
        print('\nStudent Record Management System')
        for key, (label, _) in options.items():
            print(f'{key}. {label}')
        choice = input('Choose an option: ').strip()
        action = options.get(choice)
        if action is None:
            print('Invalid choice. Try again.')
            continue
        if choice == '6':
            print('Exiting student record manager.')
            break
        action[1]()


if __name__ == '__main__':
    main_menu()
