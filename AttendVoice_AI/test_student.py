
from getpass import getpass
from app import app

with app.test_client() as client:

    # Admin Login
    email = input("Admin email: ").strip()
    password = getpass("Admin password: ")

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    print("\nLOGIN STATUS:", login_response.status_code)

    if login_response.status_code != 200:
        print(login_response.get_json())
        raise SystemExit("Admin login failed.")

    # Student Details
    full_name = input("Student full name: ").strip()
    roll_number = input("College roll number: ").strip()
    enrollment_number = input("Enrollment number: ").strip()
    student_email = input("Student email (optional): ").strip()
    mobile = input("Mobile number (optional): ").strip()

    photo_path = input(
        "Photo path: "
    ).strip()

    try:
        with open(photo_path, "rb") as photo:

            response = client.post(
                "/api/students/register",
                data={
                    "full_name": full_name,
                    "college_roll_number": roll_number,
                    "enrollment_number": enrollment_number,
                    "email": student_email,
                    "mobile": mobile,
                    "academic_class_id": "1",
                    "photo": (photo, photo_path)
                },
                content_type="multipart/form-data"
            )

        print("\nREGISTRATION STATUS:", response.status_code)
        print("\nRESULT:")
        print(response.get_json())

    except FileNotFoundError:
        print("\nERROR: Photo file not found.")
        print("Please check the photo path.")
