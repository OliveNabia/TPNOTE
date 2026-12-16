"""Stockage des données en mémoire (remplaçable plus tard par une base de données)."""
from .models import DaySchedule, School, Student


class InMemoryRepository:
    def __init__(self):
        self._schools: dict[int, School] = {}
        self._students: dict[int, Student] = {}
        self._next_school_id = 1
        self._next_student_id = 1

    def add_school(self, name: str) -> School:
        school = School(id=self._next_school_id, name=name)
        self._schools[school.id] = school
        self._next_school_id += 1
        return school

    def get_school(self, school_id: int) -> School | None:
        return self._schools.get(school_id)

    def list_schools(self) -> list[School]:
        return list(self._schools.values())

    def add_student(self, school_id: int, first_name: str, last_name: str,
                    schedule: list[DaySchedule]) -> Student:
        student = Student(id=self._next_student_id, school_id=school_id,
                          first_name=first_name, last_name=last_name,
                          schedule=schedule)
        self._students[student.id] = student
        self._next_student_id += 1
        return student

    def get_student(self, school_id: int, student_id: int) -> Student | None:
        student = self._students.get(student_id)
        if student is None or student.school_id != school_id:
            return None
        return student

    def list_students(self, school_id: int) -> list[Student]:
        return [s for s in self._students.values() if s.school_id == school_id]