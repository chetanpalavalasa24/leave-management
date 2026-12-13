from unittest.mock import patch


ADMIN = {
    "id": 12,
    "full_name": "Test Admin",
    "email": "admin@example.test",
    "role": "Admin",
}


def test_unauthenticated_admin_page_redirects_to_login(client):
    response = client.get("/admin")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


@patch("client_app.app.routes.api_call")
def test_admin_dashboard_renders_approval_controls(api_call, client):
    api_call.return_value = ({"employee": ADMIN}, 200)
    with client.session_transaction() as session:
        session["access_token"] = "server-side-test-token"

    response = client.get("/admin")

    assert response.status_code == 200
    assert b'id="approvalList"' in response.data
    assert b'id="decisionForm"' in response.data
    assert b"CLV Chetan Leave Management" in response.data


@patch("client_app.app.routes.api_call")
def test_login_stores_token_in_server_session(api_call, client):
    api_call.return_value = (
        {"access_token": "server-side-test-token", "employee": ADMIN},
        200,
    )

    response = client.post(
        "/auth/login",
        json={"email": "admin@example.test", "password": "safe-test-password"},
    )

    assert response.status_code == 200
    assert response.json["redirect"] == "/dashboard"
    assert "access_token" not in response.json
    with client.session_transaction() as session:
        assert session["access_token"] == "server-side-test-token"


def test_signup_page_renders_registration_form(client):
    response = client.get("/signup")

    assert response.status_code == 200
    assert b'id="signupForm"' in response.data
    assert b'id="signupName"' in response.data
    assert b'id="signupConfirm"' in response.data


@patch("client_app.app.routes.api_call")
def test_registration_stores_api_token_in_server_session(api_call, client):
    employee = {
        "id": 29,
        "full_name": "New Employee",
        "email": "new@example.test",
        "role": "Employee",
    }
    api_call.return_value = (
        {"access_token": "registered-user-token", "employee": employee},
        201,
    )

    response = client.post(
        "/auth/register",
        json={
            "full_name": "New Employee",
            "email": "new@example.test",
            "password": "safe-test-password",
        },
    )

    assert response.status_code == 201
    assert "access_token" not in response.json
    with client.session_transaction() as session:
        assert session["access_token"] == "registered-user-token"
        assert session["user"]["role"] == "Employee"


def test_logout_clears_the_session(client):
    with client.session_transaction() as session:
        session["access_token"] = "server-side-test-token"
        session["user"] = ADMIN

    response = client.post("/logout")

    assert response.status_code == 302
    with client.session_transaction() as session:
        assert "access_token" not in session
        assert "user" not in session


@patch("client_app.app.routes.requests.request")
def test_proxy_attaches_server_side_bearer_token(request, client):
    request.return_value.status_code = 200
    request.return_value.json.return_value = {"leaves": []}

    with client.session_transaction() as session:
        session["access_token"] = "server-side-test-token"

    response = client.get("/proxy/leaves")

    assert response.status_code == 200
    headers = request.call_args.kwargs["headers"]
    assert headers["Authorization"] == "Bearer server-side-test-token"
