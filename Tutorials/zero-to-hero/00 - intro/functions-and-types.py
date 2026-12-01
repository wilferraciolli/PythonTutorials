student_grades: dict[str, int] = {
    'Aisha': 95,
    'Carlos': 87,
    'Pryia': 92,
    'Jamal': 78,
    'Fatima': 83,
    'Li wei': 65,
    'Sam': 58,
    'Maya': 91,
}

# This should not of being a tuple, it should be a dictioinary, for the purpuse of exercise and learn it was done as a tuple
grade_scale: tuple[tuple[str, int, int], ...] = (
    ('A', 90, 100),
    ('B', 80, 89),
    ('C', 70, 79),
    ('D', 60, 69),
    ('F', 0, 59)
)


def get_students_by_grade_old_school(grade: str, student_and_grades: dict[str, int]) -> list[str]:
    low_score: int | None = None
    high_score: int | None = None

    for grade_value, low, high in grade_scale:
        if grade_value == grade:
            low_score = low
            high_score = high
            break

    print(f'Found {low_score=} and {high_score=}')
    if low_score is None or high_score is None:
        return []

    students: list[str] = []
    for student, score in student_and_grades.items():
        if score >= low_score and score <= high_score:
            students.append(student)

    return students


# get grouped by grades A, B, C... Eg 'A': [Aisha, Pria...]
students_a: list[str] = get_students_by_grade_old_school('A', student_grades)
students_b: list[str] = get_students_by_grade_old_school('B', student_grades)
students_c: list[str] = get_students_by_grade_old_school('C', student_grades)
students_d: list[str] = get_students_by_grade_old_school('D', student_grades)
students_f: list[str] = get_students_by_grade_old_school('F', student_grades)

print(students_a)
print(students_b)
print(students_c)
print(students_d)
print(students_f)

def get_students_by_grade_advanced(grade: str, student_and_grades: dict[str, int]) -> list[str]:
    # using list comprehension with a fallback of None
    match: tuple[str, int, int] | None = next((item for item in grade_scale if item[0] == grade), None)

    if not match:
        return []

    # unpack the tuple onto the values needed
    _, low_score, high_score = match

    return [
        student for student, score in student_and_grades.items() if low_score <= score <= high_score
    ]

# get grouped by grades A, B, C... Eg 'A': [Aisha, Pria...]
print('\n Using advanced Python ****** ')
students_a: list[str] = get_students_by_grade_advanced('A', student_grades)
students_b: list[str] = get_students_by_grade_advanced('B', student_grades)
students_c: list[str] = get_students_by_grade_advanced('C', student_grades)
students_d: list[str] = get_students_by_grade_advanced('D', student_grades)
students_f: list[str] = get_students_by_grade_advanced('F', student_grades)

print(students_a)
print(students_b)
print(students_c)
print(students_d)
print(students_f)

