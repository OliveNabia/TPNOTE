"""Transforme les objets métier en JSON, avec les liens vers les actions possibles."""
from .models import School, Student

TIME_FORMAT = "%H:%M"


def school_to_json(school: School) -> dict:
    base = f"/school/{school.id}"
    return {
        "id": school.id,
        "name": school.name,
        "links": [
            {"rel": "self", "href": base, "method": "GET"},
            {"rel": "students", "href": f"{base}/student", "method": "GET"},
            {"rel": "add_student", "href": f"{base}/student", "method": "POST"},
            {"rel": "students_in", "href": f"{base}/in", "method": "GET"},
            {"rel": "students_out", "href": f"{base}/out", "method": "GET"},
        ],
    }


def student_to_json(student: Student) -> dict:
    return {
        "id": student.id,
        "school_id": student.school_id,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "schedule": [
            {
                "day": d.day,
                "arrival": d.arrival.strftime(TIME_FORMAT),
                "departure": d.departure.strftime(TIME_FORMAT),
            }
            for d in student.schedule
        ],
        "links": [
            {"rel": "self", "href": f"/school/{student.school_id}/student/{student.id}", "method": "GET"},
            {"rel": "school", "href": f"/school/{student.school_id}", "method": "GET"},
        ],
    }


def presence_to_json(school_id: int, status: str, moment, students: list[Student]) -> dict:
    return {
        "school_id": school_id,
        "status": status,
        "at": moment.isoformat(timespec="minutes"),
        "count": len(students),
        "students": [
            {"id": s.id, "first_name": s.first_name, "last_name": s.last_name,
             "href": f"/school/{school_id}/student/{s.id}"}
            for s in students
        ],
    }