from flask_login import UserMixin
from datetime import datetime, timezone

from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import UniqueConstraint, CheckConstraint, JSON

from extensions import db


def utc_now():
    return datetime.now(timezone.utc)


# 1. USER ACCOUNTS
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        CheckConstraint(
            "role IN ('ADMIN', 'TEACHER', 'STUDENT')",
            name="valid_user_role"
        ),
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# 2. DEPARTMENTS
class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)


# 3. ENGINEERING BRANCHES
class Branch(db.Model):
    __tablename__ = "branches"

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False
    )
    name = db.Column(db.String(120), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)


# 4. ACADEMIC CLASSES
class AcademicClass(db.Model):
    __tablename__ = "academic_classes"

    id = db.Column(db.Integer, primary_key=True)
    branch_id = db.Column(
        db.Integer, db.ForeignKey("branches.id"), nullable=False
    )
    semester = db.Column(db.Integer, nullable=False)
    section = db.Column(db.String(10), nullable=False)
    academic_session = db.Column(db.String(20), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "branch_id", "semester", "section", "academic_session",
            name="unique_academic_class"
        ),
        CheckConstraint("semester BETWEEN 1 AND 8", name="valid_semester"),
    )


# 5. TEACHER PROFILES
class Teacher(db.Model):
    __tablename__ = "teachers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False
    )
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=False
    )


# 6. STUDENT PROFILES
class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), unique=True
    )

    full_name = db.Column(db.String(150), nullable=False)
    college_roll_number = db.Column(
        db.String(50), unique=True, nullable=False, index=True
    )
    enrollment_number = db.Column(
        db.String(80), unique=True, nullable=False, index=True
    )

    academic_class_id = db.Column(
        db.Integer, db.ForeignKey("academic_classes.id"), nullable=False
    )

    email = db.Column(db.String(150))
    mobile = db.Column(db.String(20))
    photo_path = db.Column(db.String(255))

    status = db.Column(db.String(20), default="ACTIVE", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)


# 7. SUBJECTS
class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    branch_id = db.Column(
        db.Integer, db.ForeignKey("branches.id"), nullable=False
    )

    name = db.Column(db.String(150), nullable=False)
    subject_code = db.Column(db.String(30), unique=True, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    credits = db.Column(db.Integer, default=0)


# 8. TEACHER SUBJECT ASSIGNMENTS
class TeacherAssignment(db.Model):
    __tablename__ = "teacher_assignments"

    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(
        db.Integer, db.ForeignKey("teachers.id"), nullable=False
    )
    subject_id = db.Column(
        db.Integer, db.ForeignKey("subjects.id"), nullable=False
    )
    academic_class_id = db.Column(
        db.Integer, db.ForeignKey("academic_classes.id"), nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "teacher_id", "subject_id", "academic_class_id",
            name="unique_teacher_assignment"
        ),
    )


# 9. LECTURE SESSIONS
class ClassSession(db.Model):
    __tablename__ = "class_sessions"

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(
        db.Integer, db.ForeignKey("teacher_assignments.id"), nullable=False
    )

    session_date = db.Column(db.Date, nullable=False)
    lecture_number = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="SCHEDULED", nullable=False)

    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        UniqueConstraint(
            "assignment_id", "session_date", "lecture_number",
            name="unique_lecture_session"
        ),
    )


# 10. ATTENDANCE RECORDS
class AttendanceRecord(db.Model):
    __tablename__ = "attendance_records"

    id = db.Column(db.Integer, primary_key=True)

    session_id = db.Column(
        db.Integer, db.ForeignKey("class_sessions.id"), nullable=False
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id"), nullable=False
    )
    marked_by = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )

    status = db.Column(db.String(20), nullable=False)
    marking_method = db.Column(db.String(20), nullable=False)

    marked_at = db.Column(db.DateTime(timezone=True), default=utc_now)

    __table_args__ = (
        UniqueConstraint(
            "session_id", "student_id",
            name="unique_student_attendance_per_lecture"
        ),
        CheckConstraint(
            "status IN ('PRESENT', 'ABSENT', 'LATE')",
            name="valid_attendance_status"
        ),
        CheckConstraint(
            "marking_method IN ('VOICE', 'MANUAL', 'QR')",
            name="valid_marking_method"
        ),
    )


# 11. ATTENDANCE AUDIT HISTORY
class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    actor_user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )

    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(80), nullable=False)
    entity_id = db.Column(db.Integer, nullable=False)

    old_values = db.Column(JSON)
    new_values = db.Column(JSON)

    created_at = db.Column(db.DateTime(timezone=True), default=utc_now)
