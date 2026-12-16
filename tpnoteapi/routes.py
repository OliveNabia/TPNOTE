"""Couche HTTP : lit la requête, appelle le service, renvoie la réponse JSON."""
from flask import Blueprint, request

from .serializers import presence_to_json, school_to_json, student_to_json
from .services import SchoolService
from .validation import ValidationError, parse_moment, validate_school, validate_student


class UnsupportedMediaType(Exception):
    """Le corps de la requête n'est pas du JSON."""


def _json_body() -> dict:
    if not request.is_json:
        raise UnsupportedMediaType()
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise ValidationError(["request body must be a JSON object"])
    return payload


def create_blueprint(service: SchoolService) -> Blueprint:
    bp = Blueprint("school", __name__)

    @bp.get("/")
    def index():
        return {"links": [
            {"rel": "schools", "href": "/school", "method": "GET"},
            {"rel": "create_school", "href": "/school", "method": "POST"},
        ]}

    @bp.post("/school")
    def create_school():
        name = validate_school(_json_body())
        school = service.create_school(name)
        return school_to_json(school), 201, {"Location": f"/school/{school.id}"}

    @bp.get("/school")
    def list_schools():
        schools = service.list_schools()
        return {"count": len(schools), "schools": [school_to_json(s) for s in schools]}

    @bp.get("/school/<int:school_id>")
    def get_school(school_id):
        return school_to_json(service.get_school(school_id))

    @bp.post("/school/<int:school_id>/student")
    def create_student(school_id):
        service.get_school(school_id)  # 404 avant de valider le corps
        first_name, last_name, schedule = validate_student(_json_body())
        student = service.create_student(school_id, first_name, last_name, schedule)
        location = f"/school/{school_id}/student/{student.id}"
        return student_to_json(student), 201, {"Location": location}

    @bp.get("/school/<int:school_id>/student")
    def list_students(school_id):
        students = service.list_students(school_id)
        return {"count": len(students), "students": [student_to_json(s) for s in students]}

    @bp.get("/school/<int:school_id>/student/<int:student_id>")
    def get_student(school_id, student_id):
        return student_to_json(service.get_student(school_id, student_id))

    @bp.get("/school/<int:school_id>/in")
    def students_in(school_id):
        moment = parse_moment(request.args.get("at"))
        students = service.students_in(school_id, moment)
        return presence_to_json(school_id, "in", moment, students)

    @bp.get("/school/<int:school_id>/out")
    def students_out(school_id):
        moment = parse_moment(request.args.get("at"))
        students = service.students_out(school_id, moment)
        return presence_to_json(school_id, "out", moment, students)

    return bp