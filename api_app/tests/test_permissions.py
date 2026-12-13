from api_app.app import db
from api_app.app.models import LeaveRequest


def test_employee_cannot_read_another_employees_request(
    client,
    tokens,
    leave_requests,
):
    response = client.get(
        f"/api/leaves/{leave_requests['other_employee']}",
        headers={"Authorization": f"Bearer {tokens['employee']}"},
    )

    assert response.status_code == 403
    assert response.json["message"] == "Access denied"


def test_employee_cannot_decide_a_request(
    client,
    tokens,
    leave_requests,
    app,
):
    response = client.patch(
        f"/api/leaves/{leave_requests['employee']}/decision",
        headers={"Authorization": f"Bearer {tokens['employee']}"},
        json={"status": "Approved"},
    )

    assert response.status_code == 403
    with app.app_context():
        request = db.session.get(LeaveRequest, leave_requests["employee"])
        assert request.status == "Pending"


def test_admin_can_list_all_and_decide_pending_request(
    client,
    tokens,
    leave_requests,
):
    list_response = client.get(
        "/api/leaves",
        headers={"Authorization": f"Bearer {tokens['admin']}"},
    )
    decision_response = client.patch(
        f"/api/leaves/{leave_requests['employee']}/decision",
        headers={"Authorization": f"Bearer {tokens['admin']}"},
        json={
            "status": "Approved",
            "admin_comment": "Approved for the requested dates.",
        },
    )

    assert list_response.status_code == 200
    assert list_response.json["count"] == 2
    assert decision_response.status_code == 200
    assert decision_response.json["leave"]["status"] == "Approved"
    assert decision_response.json["leave"]["admin_comment"] == (
        "Approved for the requested dates."
    )
