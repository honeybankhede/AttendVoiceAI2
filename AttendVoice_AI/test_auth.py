
from getpass import getpass

from app import app


email = input("Admin email: ").strip().lower()
password = getpass("Admin password: ")

with app.test_client() as client:

    # Test login
    response = client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    print("\nLOGIN:", response.status_code)
    print(response.get_json())

    if response.status_code != 200:
        raise SystemExit("Login test failed.")

    # Test current profile
    response = client.get("/api/auth/me")
    print("\nPROFILE:", response.status_code)
    print(response.get_json())

    # Test admin permission
    response = client.get("/api/auth/admin-check")
    print("\nADMIN ACCESS:", response.status_code)
    print(response.get_json())

    # Test logout
    response = client.post("/api/auth/logout")
    print("\nLOGOUT:", response.status_code)
    print(response.get_json())

    print("\nAuthentication tests completed.")
