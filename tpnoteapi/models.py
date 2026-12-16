"""Objets métier : une école, un étudiant et son emploi du temps."""
from dataclasses import dataclass
from datetime import datetime, time

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


@dataclass
class School:
    id: int
    name: str


@dataclass
class DaySchedule:
    day: str
    arrival: time
    departure: time


@dataclass
class Student:
    id: int
    school_id: int
    first_name: str
    last_name: str
    schedule: list[DaySchedule]

    def is_at_school(self, moment: datetime) -> bool:
        """Vrai si l'étudiant est arrivé et pas encore parti à ce moment-là."""
        day_name = DAYS[moment.weekday()]
        for day in self.schedule:
            if day.day == day_name:
                return day.arrival <= moment.time() < day.departure
        return False