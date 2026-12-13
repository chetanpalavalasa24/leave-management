def test_create_invalidates_cached_admin_leave_list(
    client,
    tokens,
):
    headers = {"Authorization": f"Bearer {tokens['admin']}"}

    first_read = client.get("/api/leaves", headers=headers)
    assert first_read.status_code == 200
    assert first_read.json["count"] == 0

    create_response = client.post(
        "/api/leaves",
        headers={"Authorization": f"Bearer {tokens['employee']}"},
        json={
            "leave_type": "Earned",
            "start_date": "2026-12-28",
            "end_date": "2026-12-29",
            "reason": "Planned time off",
        },
    )
    refreshed_read = client.get("/api/leaves", headers=headers)

    assert create_response.status_code == 201
    assert refreshed_read.status_code == 200
    assert refreshed_read.json["count"] == 1
