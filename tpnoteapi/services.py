"""Logique métier : aucune notion de HTTP ici."""
from datetime import datetime

from .models import DaySchedule, School, Student
from .repository import InMemoryRepository


class NotFoundError(Exception):
    """La ressource demandée n'existe pas."""


class SchoolService:
    def __init__(self, repository: InMemoryRepository):
        self.repository = repository

    def create_school(self, name: str) -> School:
        return self.repository.add_school(name)

    def list_schools(self) -> list[School]:
        return self.repository.list_schools()

    def get_school(self, school_id: int) -> School:
        school = self.repository.get_school(school_id)
        if school is None:
            raise NotFoundError(f"School {school_id} not found")
        return school

    def create_student(self, school_id: int, first_name: str, last_name: str,
                       schedule: list[DaySchedule]) -> Student:
        self.get_school(school_id)  # lève NotFoundError si l'école n'existe pas
        return self.repository.add_student(school_id, first_name, last_name, schedule)

    def list_students(self, school_id: int) -> list[Student]:
        self.get_school(school_id)
        return self.repository.list_students(school_id)

    def get_student(self, school_id: int, student_id: int) -> Student:
        self.get_school(school_id)
        student = self.repository.get_student(school_id, student_id)
        if student is None:
            raise NotFoundError(f"Student {student_id} not found in school {school_id}")
        return student

    def students_in(self, school_id: int, moment: datetime) -> list[Student]:
        return [s for s in self.list_students(school_id) if s.is_at_school(moment)]

    def students_out(self, school_id: int, moment: datetime) -> list[Student]:
        return [s for s in self.list_students(school_id) if not s.is_at_school(moment)]
