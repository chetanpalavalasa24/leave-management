from datetime import date

import pytest
from flask_jwt_extended import create_access_token

from api_app.app import create_app, db
from api_app.app.models import Employee, LeaveRequest


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-api-secret",
        "JWT_SECRET_KEY": "test-jwt-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "CACHE_TYPE": "SimpleCache",
        "CACHE_DEFAULT_TIMEOUT": 60,
    })

    with app.app_context():
        db.create_all()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def users(app):
    with app.app_context():
        employee = Employee(
            full_name="Test Employee",
            email="employee@example.test",
            role="Employee",
            is_active=True,
        )
        employee.set_password("employee-test-password")

        other_employee = Employee(
            full_name="Other Employee",
            email="other@example.test",
            role="Employee",
            is_active=True,
        )
        other_employee.set_password("other-test-password")

        admin = Employee(
            full_name="Test Admin",
            email="admin@example.test",
            role="Admin",
            is_active=True,
        )
        admin.set_password("admin-test-password")

        db.session.add_all([employee, other_employee, admin])
        db.session.commit()

        return {
            "employee": employee.id,
            "other_employee": other_employee.id,
            "admin": admin.id,
        }


@pytest.fixture
def tokens(app, users):
    with app.app_context():
        return {
            name: create_access_token(identity=str(user_id))
            for name, user_id in users.items()
        }


@pytest.fixture
def leave_requests(app, users):
    with app.app_context():
        employee_leave = LeaveRequest(
            employee_id=users["employee"],
            leave_type="Casual",
            start_date=date(2026, 12, 20),
            end_date=date(2026, 12, 21),
            reason="Personal appointment",
            status="Pending",
        )
        other_leave = LeaveRequest(
            employee_id=users["other_employee"],
            leave_type="Sick",
            start_date=date(2026, 12, 22),
            end_date=date(2026, 12, 22),
            reason="Medical appointment",
            status="Pending",
        )
        db.session.add_all([employee_leave, other_leave])
        db.session.commit()

        return {
            "employee": employee_leave.id,
            "other_employee": other_leave.id,
        }
