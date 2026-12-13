from datetime import date


ALLOWED_LEAVE_TYPES = {
    "Sick",
    "Casual",
    "Earned",
    "Unpaid"
}

ALLOWED_DECISIONS = {
    "Approved",
    "Rejected"
}


def validate_leave_data(data, partial=False):

    if not isinstance(data, dict):
        return None, "Valid JSON data is required"

    allowed_fields = {
        "leave_type",
        "start_date",
        "end_date",
        "reason"
    }

    unknown_fields = set(data.keys()) - allowed_fields

    if unknown_fields:
        return None, (
            "Unknown or protected fields: "
            + ", ".join(sorted(unknown_fields))
        )

    if not partial:
        missing = allowed_fields - set(data.keys())

        if missing:
            return None, (
                "Missing required fields: "
                + ", ".join(sorted(missing))
            )

    if partial and not data:
        return None, "At least one field is required"

    cleaned = {}

    for field in ("leave_type", "reason"):

        if field in data:
            value = data[field]

            if not isinstance(value, str) or not value.strip():
                return None, f"{field} cannot be empty"

            cleaned[field] = value.strip()

    if "leave_type" in cleaned:

        if cleaned["leave_type"] not in ALLOWED_LEAVE_TYPES:
            return None, "Invalid leave type"

    if "reason" in cleaned:

        if len(cleaned["reason"]) > 1000:
            return None, "Reason cannot exceed 1000 characters"

    for field in ("start_date", "end_date"):

        if field in data:

            value = data[field]

            if not isinstance(value, str):
                return None, f"{field} must be a date string"

            try:
                cleaned[field] = date.fromisoformat(value)

            except ValueError:
                return None, (
                    f"{field} must use YYYY-MM-DD format"
                )

    if (
        "start_date" in cleaned
        and "end_date" in cleaned
        and cleaned["end_date"] < cleaned["start_date"]
    ):
        return None, "End date cannot be before start date"

    return cleaned, None


def validate_final_date_range(start_date, end_date):

    if end_date < start_date:
        return "End date cannot be before start date"

    return None


def validate_decision(data):

    if not isinstance(data, dict):
        return None, "Valid JSON data is required"

    allowed_fields = {
        "status",
        "admin_comment"
    }

    unknown_fields = set(data.keys()) - allowed_fields

    if unknown_fields:
        return None, "Unknown decision fields"

    status = data.get("status")

    if status not in ALLOWED_DECISIONS:
        return None, "Status must be Approved or Rejected"

    comment = data.get("admin_comment", "")

    if comment is None:
        comment = ""

    if not isinstance(comment, str):
        return None, "Admin comment must be text"

    comment = comment.strip()

    if len(comment) > 1000:
        return None, "Admin comment cannot exceed 1000 characters"

    return {
        "status": status,
        "admin_comment": comment or None
    }, None