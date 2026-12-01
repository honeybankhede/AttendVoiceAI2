
import os
import uuid

from flask import (
    Blueprint,
    request,
    jsonify,
    current_app,
    send_from_directory,
    url_for
)
from werkzeug.utils import secure_filename

from extensions import db
from models import Student, AcademicClass
from auth_routes import roles_required


student_bp = Blueprint("students", __name__)


# Check allowed photo extension
def allowed_photo(filename):

    if "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    return extension in current_app.config["ALLOWED_PHOTO_EXTENSIONS"]


# Convert student data into JSON
def student_to_json(student):

    return {
        "id": student.id,
        "full_name": student.full_name,
        "college_roll_number": student.college_roll_number,
        "enrollment_number": student.enrollment_number,
        "academic_class_id": student.academic_class_id,
        "email": student.email,
        "mobile": student.mobile,
        "status": student.status,
        "photo_url": url_for(
            "students.student_photo",
            filename=student.photo_path
        ) if student.photo_path else None
    }


# --------------------------------------------------
# 1. REGISTER STUDENT
# POST /api/students/register
# --------------------------------------------------

@student_bp.route("/register", methods=["POST"])
@roles_required("ADMIN")
def register_student():

    full_name = request.form.get("full_name", "").strip()
    roll_number = request.form.get("college_roll_number", "").strip()
    enrollment_number = request.form.get("enrollment_number", "").strip()
    email = request.form.get("email", "").strip().lower()
    mobile = request.form.get("mobile", "").strip()
    academic_class_id = request.form.get("academic_class_id", "").strip()

    if not all([
        full_name,
        roll_number,
        enrollment_number,
        academic_class_id
    ]):
        return jsonify({
            "status": "error",
            "message": "Name, roll number, enrollment number and class are required."
        }), 400

    try:
        academic_class_id = int(academic_class_id)
    except (ValueError, TypeError):
        return jsonify({
            "status": "error",
            "message": "Invalid academic class ID."
        }), 400

    academic_class = db.session.get(
        AcademicClass,
        academic_class_id
    )

    if not academic_class:
        return jsonify({
            "status": "error",
            "message": "Academic class not found."
        }), 404

    existing_roll = Student.query.filter_by(
        college_roll_number=roll_number
    ).first()

    if existing_roll:
        return jsonify({
            "status": "error",
            "message": "This college roll number already exists."
        }), 409

    existing_enrollment = Student.query.filter_by(
        enrollment_number=enrollment_number
    ).first()

    if existing_enrollment:
        return jsonify({
            "status": "error",
            "message": "This enrollment number already exists."
        }), 409

    photo = request.files.get("photo")

    if not photo or not photo.filename:
        return jsonify({
            "status": "error",
            "message": "Student photograph is required."
        }), 400

    if not allowed_photo(photo.filename):
        return jsonify({
            "status": "error",
            "message": "Only JPG, JPEG, PNG and WEBP photos are allowed."
        }), 400

    original_name = secure_filename(photo.filename)

    if "." not in original_name:
        return jsonify({
            "status": "error",
            "message": "Invalid photo filename."
        }), 400

    extension = original_name.rsplit(".", 1)[1].lower()
    new_filename = f"{uuid.uuid4().hex}.{extension}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)

    photo_path = os.path.join(upload_folder, new_filename)

    try:
        photo.save(photo_path)

        student = Student(
            full_name=full_name,
            college_roll_number=roll_number,
            enrollment_number=enrollment_number,
            academic_class_id=academic_class_id,
            email=email or None,
            mobile=mobile or None,
            photo_path=new_filename,
            status="ACTIVE"
        )

        db.session.add(student)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Student registered successfully.",
            "student": student_to_json(student)
        }), 201

    except Exception:
        db.session.rollback()

        if os.path.exists(photo_path):
            os.remove(photo_path)

        current_app.logger.exception(
            "Student registration failed"
        )

        return jsonify({
            "status": "error",
            "message": "Student registration failed."
        }), 500


# --------------------------------------------------
# 2. GET ALL STUDENTS
# GET /api/students/
# --------------------------------------------------

@student_bp.route("/", methods=["GET"])
@roles_required("ADMIN")
def get_all_students():

    students = Student.query.order_by(
        Student.id.desc()
    ).all()

    return jsonify({
        "status": "success",
        "total_students": len(students),
        "students": [
            student_to_json(student)
            for student in students
        ]
    }), 200


# --------------------------------------------------
# 3. GET SINGLE STUDENT PROFILE
# GET /api/students/1
# --------------------------------------------------

@student_bp.route("/<int:student_id>", methods=["GET"])
@roles_required("ADMIN")
def get_student_profile(student_id):

    student = db.session.get(
        Student,
        student_id
    )

    if not student:
        return jsonify({
            "status": "error",
            "message": "Student not found."
        }), 404

    return jsonify({
        "status": "success",
        "student": student_to_json(student)
    }), 200


# --------------------------------------------------
# 4. DISPLAY STUDENT PHOTO
# GET /api/students/photo/filename.jpg
# --------------------------------------------------

@student_bp.route("/photo/<path:filename>", methods=["GET"])
@roles_required("ADMIN")
def student_photo(filename):

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        filename
    )
