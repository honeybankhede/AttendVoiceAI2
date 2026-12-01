
from app import app
from extensions import db
from models import Department, Branch, AcademicClass

with app.app_context():

    try:
        # Create Department
        department = Department.query.filter_by(
            code="CSE"
        ).first()

        if not department:
            department = Department(
                name="Computer Science and Engineering",
                code="CSE"
            )
            db.session.add(department)
            db.session.flush()

        # Create Branch
        branch = Branch.query.filter_by(
            code="CSE"
        ).first()

        if not branch:
            branch = Branch(
                department_id=department.id,
                name="Computer Science and Engineering",
                code="CSE"
            )
            db.session.add(branch)
            db.session.flush()

        # Create Academic Class
        academic_class = AcademicClass.query.filter_by(
            branch_id=branch.id,
            semester=3,
            section="A4",
            academic_session="2026-2027"
        ).first()

        if not academic_class:
            academic_class = AcademicClass(
                branch_id=branch.id,
                semester=3,
                section="A4",
                academic_session="2026-2027"
            )
            db.session.add(academic_class)

        db.session.commit()

        print("\nAcademic setup completed successfully!")
        print("--------------------------------------")
        print("Department: Computer Science and Engineering")
        print("Branch: CSE")
        print("Semester: 3")
        print("Section: A4")
        print("Academic Session: 2026-2027")
        print("Academic Class ID:", academic_class.id)

    except Exception:
        db.session.rollback()
        print("Academic setup failed.")
        raise
