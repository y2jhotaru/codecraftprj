from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

# Keep trailing slash flexible so both /api/courses and /api/courses/ work.
app.url_map.strict_slashes = False

# Store course data in a single JSON file in the project root.
DATA_FILE = Path(__file__).parent / "courses.json"
ALLOWED_STATUSES = {"Not Started", "In Progress", "Completed"}
REQUIRED_FIELDS = ["name", "description", "target_date", "status"]
COURSE_NOT_FOUND = "Course not found"
CORS_ALLOWED_ORIGIN = "*"


class DataFileError(Exception):
    """Raised when reading/writing the JSON file fails."""


class ValidationError(Exception):
    """Raised when request payload validation fails."""


def ensure_data_file_exists() -> None:
    """Create courses.json automatically if it does not exist yet."""
    try:
        if not DATA_FILE.exists():
            DATA_FILE.write_text("[]\n", encoding="utf-8")
    except OSError as exc:
        raise DataFileError(f"Unable to create data file: {exc}") from exc


def load_courses() -> list[dict[str, Any]]:
    """Load and return all courses from courses.json."""
    ensure_data_file_exists()
    try:
        raw_text = DATA_FILE.read_text(encoding="utf-8").strip()
        if not raw_text:
            return []
        parsed = json.loads(raw_text)
    except (OSError, json.JSONDecodeError) as exc:
        raise DataFileError(f"Unable to read data file: {exc}") from exc

    # If file contents are not a list, treat it as invalid data.
    if not isinstance(parsed, list):
        raise DataFileError("Invalid JSON format: top-level value must be a list")

    return parsed


def save_courses(courses: list[dict[str, Any]]) -> None:
    """Persist the full course list to courses.json."""
    try:
        DATA_FILE.write_text(json.dumps(courses, indent=2), encoding="utf-8")
    except OSError as exc:
        raise DataFileError(f"Unable to write data file: {exc}") from exc


def next_course_id(courses: list[dict[str, Any]]) -> int:
    """Generate the next numeric id, starting from 1."""
    if not courses:
        return 1

    try:
        max_id = max(int(course.get("id", 0)) for course in courses)
    except (TypeError, ValueError) as exc:
        raise DataFileError(f"Invalid course id in data file: {exc}") from exc

    return max_id + 1


def validate_date(date_value: str) -> bool:
    """Check that target_date is exactly in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_course_payload(payload: Any) -> tuple[bool, str]:
    """Validate required fields and allowed values for create/update."""
    if not isinstance(payload, dict):
        return False, "Request body must be a JSON object"

    missing_fields = [field for field in REQUIRED_FIELDS if field not in payload]
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"

    if not str(payload.get("name", "")).strip():
        return False, "'name' is required"

    if not str(payload.get("description", "")).strip():
        return False, "'description' is required"

    target_date = str(payload.get("target_date", ""))
    if not validate_date(target_date):
        return False, "'target_date' must be in YYYY-MM-DD format"

    if payload.get("status") not in ALLOWED_STATUSES:
        allowed = ", ".join(sorted(ALLOWED_STATUSES))
        return False, f"Invalid status. Must be one of: {allowed}"

    return True, ""


def find_course(courses: list[dict[str, Any]], course_id: int) -> dict[str, Any] | None:
    """Find and return one course by id."""
    for course in courses:
        try:
            parsed_id = int(course.get("id", 0))
        except (TypeError, ValueError) as exc:
            raise DataFileError(f"Invalid course id in data file: {exc}") from exc

        if parsed_id == course_id:
            return course
    return None


@app.errorhandler(DataFileError)
def handle_data_file_error(error: DataFileError):
    """Return a clear 500 response when file operations fail."""
    return jsonify({"error": str(error)}), 500


@app.errorhandler(Exception)
def handle_unexpected_error(error: Exception):
    """Ensure all unhandled failures return consistent JSON errors."""
    if isinstance(error, HTTPException):
        status_code = error.code or 500
        return jsonify({"error": error.description}), status_code
    return jsonify({"error": "Internal server error"}), 500


@app.after_request
def add_cors_headers(response):
    """Allow the static frontend to call this API from a different origin."""
    response.headers["Access-Control-Allow-Origin"] = CORS_ALLOWED_ORIGIN
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    return response


@app.post("/api/courses")
def create_course():
    """POST /api/courses -> Add a new course."""
    payload = request.get_json(silent=True) or {}
    is_valid, error_message = validate_course_payload(payload)
    if not is_valid:
        return jsonify({"error": error_message}), 400

    courses = load_courses()
    created_at = datetime.now(timezone.utc).isoformat()

    new_course = {
        "id": next_course_id(courses),
        "name": str(payload["name"]).strip(),
        "description": str(payload["description"]).strip(),
        "target_date": str(payload["target_date"]),
        "status": payload["status"],
        "created_at": created_at,
    }

    courses.append(new_course)
    save_courses(courses)
    return jsonify(new_course), 201


@app.get("/api/courses")
def get_all_courses():
    """GET /api/courses -> Return every course."""
    courses = load_courses()
    return jsonify(courses)


@app.get("/api/courses/stats")
def get_course_stats():
    """GET /api/courses/stats -> Return aggregate course statistics."""
    courses = load_courses()
    status_counts = dict.fromkeys(sorted(ALLOWED_STATUSES), 0)

    for course in courses:
        status = course.get("status")
        if status in status_counts:
            status_counts[status] += 1

    stats = {
        "total_courses": len(courses),
        "courses_by_status": status_counts,
    }
    return jsonify(stats)


@app.get("/api/courses/<int:course_id>")
def get_course(course_id: int):
    """GET /api/courses/<id> -> Return one course by id."""
    courses = load_courses()
    course = find_course(courses, course_id)
    if not course:
        return jsonify({"error": COURSE_NOT_FOUND}), 404
    return jsonify(course)


@app.put("/api/courses/<int:course_id>")
def update_course(course_id: int):
    """PUT /api/courses/<id> -> Replace a course with new values."""
    payload = request.get_json(silent=True) or {}
    is_valid, error_message = validate_course_payload(payload)
    if not is_valid:
        return jsonify({"error": error_message}), 400

    courses = load_courses()
    course = find_course(courses, course_id)
    if not course:
        return jsonify({"error": COURSE_NOT_FOUND}), 404

    # Keep original id/created_at, update only editable fields.
    course["name"] = str(payload["name"]).strip()
    course["description"] = str(payload["description"]).strip()
    course["target_date"] = str(payload["target_date"])
    course["status"] = payload["status"]

    save_courses(courses)
    return jsonify(course)


@app.delete("/api/courses/<int:course_id>")
def delete_course(course_id: int):
    """DELETE /api/courses/<id> -> Remove a course."""
    courses = load_courses()
    course = find_course(courses, course_id)
    if not course:
        return jsonify({"error": COURSE_NOT_FOUND}), 404

    try:
        updated_courses = [item for item in courses if int(item.get("id", 0)) != course_id]
    except (TypeError, ValueError) as exc:
        raise DataFileError(f"Invalid course id in data file: {exc}") from exc

    save_courses(updated_courses)
    return jsonify({"message": f"Course {course_id} deleted"})


if __name__ == "__main__":
    # Debug mode is useful while learning Flask basics.
    app.run(debug=True)
