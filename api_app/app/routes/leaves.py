import json
import hashlib

from flask import (
    Blueprint,
    request,
    jsonify,
    current_app
)

from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity
)

from sqlalchemy.exc import SQLAlchemyError

from .. import db, cache
from ..models import Employee, LeaveRequest

from ..services.leave_service import (
    validate_leave_data,
    validate_final_date_range,
    validate_decision
)


leaves_bp = Blueprint(
    "leaves",
    __name__,
    url_prefix="/api/leaves"
)


CACHE_TIMEOUT = 60
CACHE_VERSION_KEY = "leave_requests_version"


def get_current_employee():
    employee_id = get_jwt_identity()

    try:
        employee_id = int(employee_id)
    except (TypeError, ValueError):
        return None

    employee = db.session.get(
        Employee,
        employee_id
    )

    if employee is None or not employee.is_active:
        return None

    return employee


def error_response(message, status_code):
    return jsonify({
        "message": message
    }), status_code


def save_changes():
    try:
        db.session.commit()
        return True

    except SQLAlchemyError:
        db.session.rollback()

        current_app.logger.exception(
            "Database operation failed"
        )

        return False


def get_cache_version():
    version = cache.get(CACHE_VERSION_KEY)

    if version is None:
        version = 1
        cache.set(CACHE_VERSION_KEY, version, timeout=0)

    return version


def invalidate_leave_cache():
    version = get_cache_version() + 1

    cache.set(
        CACHE_VERSION_KEY,
        version,
        timeout=0
    )

    current_app.logger.info(
        "Leave cache invalidated. Version=%s",
        version
    )


def create_cache_key(employee, filters):
    version = get_cache_version()

    cache_data = {
        "version": version,
        "employee_id": employee.id,
        "role": employee.role,
        "filters": filters
    }

    serialized = json.dumps(
        cache_data,
        sort_keys=True
    )

    digest = hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()

    return f"leave_list:{digest}"


@leaves_bp.route("", methods=["GET"])
@jwt_required()
def list_leaves():
    employee = get_current_employee()

    if employee is None:
        return error_response(
            "Account unavailable",
            403
        )

    if employee.role not in ("Employee", "Admin"):
        return error_response(
            "Access denied",
            403
        )

    status = request.args.get("status")
    employee_id = request.args.get("employee_id")

    if status:
        if status not in {
            "Pending",
            "Approved",
            "Rejected"
        }:
            return error_response(
                "Invalid status filter",
                400
            )

    if employee.role == "Admin" and employee_id:
        try:
            employee_id = int(employee_id)
        except ValueError:
            return error_response(
                "Invalid employee ID",
                400
            )

    filters = {
        "status": status,
        "employee_id": (
            employee_id
            if employee.role == "Admin"
            else None
        )
    }

    cache_key = create_cache_key(
        employee,
        filters
    )

    cached_result = cache.get(cache_key)

    if cached_result is not None:
        current_app.logger.info(
            "Leave cache HIT for employee_id=%s",
            employee.id
        )

        return jsonify(cached_result), 200

    current_app.logger.info(
        "Leave cache MISS for employee_id=%s",
        employee.id
    )

    query = LeaveRequest.query

    if employee.role == "Employee":
        query = query.filter_by(
            employee_id=employee.id
        )

    elif employee_id:
        query = query.filter_by(
            employee_id=employee_id
        )

    if status:
        query = query.filter_by(
            status=status
        )

    leaves = query.order_by(
        LeaveRequest.created_at.desc(),
        LeaveRequest.id.desc()
    ).all()

    result = {
        "message": "Leave requests retrieved successfully",
        "count": len(leaves),
        "leaves": [
            leave.to_dict()
            for leave in leaves
        ]
    }

    cache.set(
        cache_key,
        result,
        timeout=CACHE_TIMEOUT
    )

    return jsonify(result), 200


@leaves_bp.route("", methods=["POST"])
@jwt_required()
def create_leave():
    employee = get_current_employee()

    if employee is None:
        return error_response(
            "Account unavailable",
            403
        )

    if employee.role != "Employee":
        return error_response(
            "Only employees can create leave requests",
            403
        )

    data = request.get_json(silent=True)

    cleaned, error = validate_leave_data(data)

    if error:
        return error_response(error, 400)

    leave = LeaveRequest(
        employee_id=employee.id,
        leave_type=cleaned["leave_type"],
        start_date=cleaned["start_date"],
        end_date=cleaned["end_date"],
        reason=cleaned["reason"],
        status="Pending"
    )

    db.session.add(leave)

    if not save_changes():
        return error_response(
            "Unable to create leave request",
            500
        )

    invalidate_leave_cache()

    current_app.logger.info(
        "Leave created: id=%s employee_id=%s",
        leave.id,
        employee.id
    )

    return jsonify({
        "message": "Leave request created successfully",
        "leave": leave.to_dict()
    }), 201


@leaves_bp.route(
    "/<int:leave_id>",
    methods=["GET"]
)
@jwt_required()
def get_leave(leave_id):
    employee = get_current_employee()

    if employee is None:
        return error_response(
            "Account unavailable",
            403
        )

    leave = db.session.get(
        LeaveRequest,
        leave_id
    )

    if leave is None:
        return error_response(
            "Leave request not found",
            404
        )

    if employee.role == "Employee":
        if leave.employee_id != employee.id:
            return error_response(
                "Access denied",
                403
            )

    elif employee.role != "Admin":
        return error_response(
            "Access denied",
            403
        )

    return jsonify({
        "message": "Leave request retrieved successfully",
        "leave": leave.to_dict()
    }), 200


@leaves_bp.route(
    "/<int:leave_id>",
    methods=["PUT", "PATCH"]
)
@jwt_required()
def update_leave(leave_id):
    employee = get_current_employee()

    if employee is None:
        return error_response(
            "Account unavailable",
            403
        )

    if employee.role != "Employee":
        return error_response(
            "Employee access required",
            403
        )

    leave = db.session.get(
        LeaveRequest,
        leave_id
    )

    if leave is None:
        return error_response(
            "Leave request not found",
            404
        )

    if leave.employee_id != employee.id:
        return error_response(
            "Access denied",
            403
        )

    if leave.status != "Pending":
        return error_response(
            "Only Pending requests can be updated",
            409
        )

    data = request.get_json(silent=True)

    cleaned, error = validate_leave_data(
        data,
        partial=request.method == "PATCH"
    )

    if error:
        return error_response(error, 400)

    start_date = cleaned.get(
        "start_date",
        leave.start_date
    )

    end_date = cleaned.get(
        "end_date",
        leave.end_date
    )

    date_error = validate_final_date_range(
        start_date,
        end_date
    )

    if date_error:
        return error_response(
            date_error,
            400
        )

    for field, value in cleaned.items():
        setattr(
            leave,
            field,
            value
        )

    if not save_changes():
        return error_response(
            "Unable to update leave request",
            500
        )

    invalidate_leave_cache()

    current_app.logger.info(
        "Leave updated: id=%s employee_id=%s",
        leave.id,
        employee.id
    )

    return jsonify({
        "message": "Leave request updated successfully",
        "leave": leave.to_dict()
    }), 200


@leaves_bp.route(
    "/<int:leave_id>",
    methods=["DELETE"]
)
@jwt_required()
def delete_leave(leave_id):
    employee = get_current_employee()

    if employee is None:
        return error_response(
            "Account unavailable",
            403
        )

    if employee.role != "Employee":
        return error_response(
            "Employee access required",
            403
        )

    leave = db.session.get(
        LeaveRequest,
        leave_id
    )

    if leave is None:
        return error_response(
            "Leave request not found",
            404
        )

    if leave.employee_id != employee.id:
        return error_response(
            "Access denied",
            403
        )

    if leave.status != "Pending":
        return error_response(
            "Only Pending requests can be cancelled",
            409
        )

    db.session.delete(leave)

    if not save_changes():
        return error_response(
            "Unable to cancel leave request",
            500
        )

    invalidate_leave_cache()

    current_app.logger.info(
        "Leave cancelled: id=%s employee_id=%s",
        leave_id,
        employee.id
    )

    return jsonify({
        "message": "Leave request cancelled successfully"
    }), 200


@leaves_bp.route(
    "/<int:leave_id>/decision",
    methods=["PATCH"]
)
@jwt_required()
def decide_leave(leave_id):
    employee = get_current_employee()

    if employee is None:
        return error_response(
            "Account unavailable",
            403
        )

    if employee.role != "Admin":
        return error_response(
            "Admin access required",
            403
        )

    leave = db.session.get(
        LeaveRequest,
        leave_id
    )

    if leave is None:
        return error_response(
            "Leave request not found",
            404
        )

    if leave.status != "Pending":
        return error_response(
            "Only Pending requests can be decided",
            409
        )

    data = request.get_json(silent=True)

    cleaned, error = validate_decision(data)

    if error:
        return error_response(error, 400)

    leave.status = cleaned["status"]
    leave.admin_comment = cleaned["admin_comment"]

    if not save_changes():
        return error_response(
            "Unable to update decision",
            500
        )

    invalidate_leave_cache()

    current_app.logger.info(
        "Admin decision: leave_id=%s admin_id=%s status=%s",
        leave.id,
        employee.id,
        leave.status
    )

    return jsonify({
        "message": "Leave decision updated successfully",
        "leave": leave.to_dict()
    }), 200