def test_employee_list_contains_only_own_requests(
    client,
    tokens,
    leave_requests,
):
    response = client.get(
        "/api/leaves",
        headers={"Authorization": f"Bearer {tokens['employee']}"},
    )

    assert response.status_code == 200
    assert response.json["count"] == 1
    assert response.json["leaves"][0]["id"] == leave_requests["employee"]


def test_employee_can_create_leave_request(client, tokens):
    response = client.post(
        "/api/leaves",
        headers={"Authorization": f"Bearer {tokens['employee']}"},
        json={
            "leave_type": "Casual",
            "start_date": "2026-12-24",
            "end_date": "2026-12-25",
            "reason": "Family event",
        },
    )

    assert response.status_code == 201
    assert response.json["leave"]["status"] == "Pending"
    assert response.json["leave"]["reason"] == "Family event"


def test_create_rejects_missing_required_fields(client, tokens):
    response = client.post(
        "/api/leaves",
        headers={"Authorization": f"Bearer {tokens['employee']}"},
        json={"leave_type": "Casual"},
    )

    assert response.status_code == 400
    assert "Missing required fields" in response.json["message"]


def test_create_rejects_end_date_before_start_date(client, tokens):
    response = client.post(
        "/api/leaves",
        headers={"Authorization": f"Bearer {tokens['employee']}"},
        json={
            "leave_type": "Casual",
            "start_date": "2026-12-25",
            "end_date": "2026-12-24",
            "reason": "Family event",
        },
    )

    assert response.status_code == 400
    assert response.json["message"] == "End date cannot be before start date"
