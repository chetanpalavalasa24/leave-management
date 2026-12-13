def test_login_returns_access_token_and_identity(client, users):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.test",
            "password": "admin-test-password",
        },
    )

    assert response.status_code == 200
    assert response.json["access_token"]
    assert response.json["employee"]["role"] == "Admin"
    assert "password_hash" not in response.json["employee"]


def test_login_rejects_invalid_password(client, users):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.test",
            "password": "incorrect",
        },
    )

    assert response.status_code == 401
    assert response.json["message"] == "Invalid email or password"


def test_employee_can_register_without_selecting_admin_role(client):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "New Employee",
            "email": " New.Employee@Example.Test ",
            "password": "secure-test-password",
            "role": "Admin",
        },
    )

    assert response.status_code == 201
    assert response.json["employee"]["email"] == "new.employee@example.test"
    assert response.json["employee"]["role"] == "Employee"
    assert response.json["access_token"]


def test_registration_rejects_duplicate_email(client, users):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "Duplicate User",
            "email": "EMPLOYEE@example.test",
            "password": "secure-test-password",
        },
    )

    assert response.status_code == 409
    assert "already exists" in response.json["message"]


def test_registration_rejects_short_password(client):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "New Employee",
            "email": "new@example.test",
            "password": "short",
        },
    )

    assert response.status_code == 400
    assert "8 and 128 characters" in response.json["message"]
