import re

from flask import Blueprint, request, jsonify, current_app
from sqlalchemy.exc import IntegrityError

from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)

from .. import db
from ..models import Employee


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth"
)

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "message": "Valid JSON data is required"
        }), 400

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")

    if not all(isinstance(value, str) for value in (full_name, email, password)):
        return jsonify({
            "message": "Name, email, and password are required"
        }), 400

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name or len(full_name) > 100:
        return jsonify({
            "message": "Name must be between 1 and 100 characters"
        }), 400

    if len(email) > 120 or not EMAIL_PATTERN.fullmatch(email):
        return jsonify({
            "message": "Enter a valid email address"
        }), 400

    if len(password) < 8 or len(password) > 128:
        return jsonify({
            "message": "Password must be between 8 and 128 characters"
        }), 400

    if Employee.query.filter_by(email=email).first():
        return jsonify({
            "message": "An account with this email already exists"
        }), 409

    employee = Employee(
        full_name=full_name,
        email=email,
        role="Employee",
        is_active=True
    )
    employee.set_password(password)
    db.session.add(employee)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "message": "An account with this email already exists"
        }), 409

    access_token = create_access_token(
        identity=str(employee.id),
        additional_claims={
            "role": employee.role
        }
    )

    current_app.logger.info(
        "Employee account registered: employee_id=%s",
        employee.id
    )

    return jsonify({
        "message": "Account created successfully",
        "access_token": access_token,
        "token_type": "Bearer",
        "employee": employee.to_dict()
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "message": "Valid JSON data is required"
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "message": "Email and password are required"
        }), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "message": "Email and password are required"
        }), 400

    employee = Employee.query.filter_by(
        email=email
    ).first()

    if employee is None or not employee.check_password(password):
        current_app.logger.warning(
            "Failed login attempt"
        )

        return jsonify({
            "message": "Invalid email or password"
        }), 401

    if not employee.is_active:
        return jsonify({
            "message": "Account is inactive"
        }), 403

    access_token = create_access_token(
        identity=str(employee.id),
        additional_claims={
            "role": employee.role
        }
    )

    current_app.logger.info(
        "Successful login for employee ID %s",
        employee.id
    )

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "Bearer",
        "employee": employee.to_dict()
    }), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():

    employee_id = get_jwt_identity()

    employee = Employee.query.get(
        int(employee_id)
    )

    if employee is None:
        return jsonify({
            "message": "Employee not found"
        }), 404

    if not employee.is_active:
        return jsonify({
            "message": "Account is inactive"
        }), 403

    return jsonify({
        "message": "Current user retrieved successfully",
        "employee": employee.to_dict()
    }), 200


@auth_bp.route("/admin-check", methods=["GET"])
@jwt_required()
def admin_check():

    employee_id = get_jwt_identity()

    employee = Employee.query.get(
        int(employee_id)
    )

    if employee is None or not employee.is_active:
        return jsonify({
            "message": "Account is unavailable"
        }), 403

    if employee.role != "Admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    return jsonify({
        "message": "Admin access granted"
    }), 200