
from app import app

with app.test_client() as client:

    # Admin login
    email = input("Admin email: ").strip()
    password = input("Admin password: ")

    login = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    print("\nLOGIN STATUS:", login.status_code)

    if login.status_code != 200:
        print(login.get_json())
        raise SystemExit("Login failed.")

    # Get student profile
    response = client.get("/api/students/1")

    print("\nPROFILE STATUS:", response.status_code)
    data = response.get_json()
    print("\nSTUDENT PROFILE:")
    print(data)

    if response.status_code == 200:
        photo_url = data["student"].get("photo_url")

        if photo_url:
            photo_response = client.get(photo_url)

            print("\nPHOTO STATUS:", photo_response.status_code)
            print("PHOTO CONTENT TYPE:",
                  photo_response.content_type)

            if photo_response.status_code == 200:
                with open("student_profile_photo.jpg", "wb") as file:
                    file.write(photo_response.data)

                print("\nPhoto saved as student_profile_photo.jpg")
