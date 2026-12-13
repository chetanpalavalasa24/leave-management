from functools import wraps

import requests

from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for
)


# ==========================================
# FRONTEND BLUEPRINT
# ==========================================

bp = Blueprint("web", __name__)


# ==========================================
# BACKEND API COMMUNICATION
# ==========================================

def api_call(method, path, payload=None, params=None, token=None):

    headers = {}

    if token is None:
        token = session.get("access_token")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method=method,
            url=current_app.config["API_BASE_URL"] + path,
            json=payload,
            params=params,
            headers=headers,
            timeout=10
        )

        try:
            data = response.json()

        except ValueError:
            data = {
                "message": "Unexpected response from API"
            }

        return data, response.status_code

    except requests.RequestException:

        current_app.logger.exception(
            "Backend API connection failed: method=%s path=%s",
            method,
            path
        )

        return {
            "message": "Backend API unavailable. Check Terminal 1."
        }, 503


# ==========================================
# LOGIN REQUIRED DECORATOR
# ==========================================

def login_required(view):

    @wraps(view)
    def wrapped(*args, **kwargs):

        if not session.get("access_token"):

            current_app.logger.warning(
                "Unauthenticated client page access: path=%s",
                request.path
            )

            return redirect(
                url_for("web.login")
            )

        data, status = api_call(
            "GET",
            "/api/auth/me"
        )

        if status == 503:
            return (
                "Backend API is temporarily unavailable.",
                503
            )

        if status != 200:

            current_app.logger.warning(
                "Client session validation failed: status=%s",
                status
            )

            session.clear()

            return redirect(
                url_for("web.login")
            )

        session["user"] = data["employee"]

        return view(*args, **kwargs)

    return wrapped


# ==========================================
# HOME PAGE
# ==========================================

@bp.route("/", methods=["GET"])
def home():

    if session.get("access_token"):
        return redirect(
            url_for("web.dashboard")
        )

    return redirect(
        url_for("web.login")
    )


# ==========================================
# LOGIN PAGE
# ==========================================

@bp.route("/login", methods=["GET"])
def login():

    if session.get("access_token"):
        return redirect(
            url_for("web.dashboard")
        )

    return render_template(
        "login.html",
        auth_mode="login"
    )


@bp.route("/signup", methods=["GET"])
def signup():

    if session.get("access_token"):
        return redirect(
            url_for("web.dashboard")
        )

    return render_template(
        "login.html",
        auth_mode="signup"
    )


# ==========================================
# LOGIN ACTION
# ==========================================

@bp.route("/auth/login", methods=["POST"])
def login_action():

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):

        current_app.logger.warning(
            "Client login rejected: invalid JSON"
        )

        return jsonify({
            "message": "Valid login details are required"
        }), 400

    data, status = api_call(
        "POST",
        "/api/auth/login",
        payload=payload,
        token=""
    )

    if status == 200:

        session.clear()

        session["access_token"] = data["access_token"]
        session["user"] = data["employee"]

        current_app.logger.info(
            "Client login successful: employee_id=%s role=%s",
            data["employee"]["id"],
            data["employee"]["role"]
        )

        return jsonify({
            "message": "Login successful",
            "redirect": url_for("web.dashboard")
        }), 200

    current_app.logger.warning(
        "Client login failed: status=%s",
        status
    )

    return jsonify({
        "message": data.get(
            "message",
            "Login failed"
        )
    }), status


@bp.route("/auth/register", methods=["POST"])
def register_action():

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({
            "message": "Valid registration details are required"
        }), 400

    data, status = api_call(
        "POST",
        "/api/auth/register",
        payload=payload,
        token=""
    )

    if status == 201:
        session.clear()
        session["access_token"] = data["access_token"]
        session["user"] = data["employee"]

        current_app.logger.info(
            "Client employee registration successful: employee_id=%s",
            data["employee"]["id"]
        )

        return jsonify({
            "message": "Account created successfully",
            "redirect": url_for("web.dashboard")
        }), 201

    current_app.logger.warning(
        "Client employee registration failed: status=%s",
        status
    )

    return jsonify({
        "message": data.get(
            "message",
            "Account registration failed"
        )
    }), status


# ==========================================
# LOGOUT
# ==========================================

@bp.route("/logout", methods=["POST"])
def logout():

    employee_id = session.get(
        "user",
        {}
    ).get("id")

    current_app.logger.info(
        "Client logout: employee_id=%s",
        employee_id
    )

    session.clear()

    return redirect(
        url_for("web.login")
    )


# ==========================================
# EMPLOYEE DASHBOARD
# ==========================================

@bp.route("/dashboard", methods=["GET"])
@login_required
def dashboard():

    current_app.logger.info(
        "Dashboard accessed: employee_id=%s",
        session["user"]["id"]
    )

    return render_template(
        "employee_dashboard.html",
        page="dashboard",
        user=session["user"]
    )


# ==========================================
# LEAVE REQUESTS PAGE
# ==========================================

@bp.route("/requests", methods=["GET"])
@login_required
def requests_page():

    current_app.logger.info(
        "Leave requests page accessed: employee_id=%s",
        session["user"]["id"]
    )

    return render_template(
        "leave_list.html",
        page="requests",
        user=session["user"]
    )


# ==========================================
# APPLY LEAVE PAGE
# ==========================================

@bp.route("/apply", methods=["GET"])
@login_required
def apply_page():

    if session["user"]["role"] != "Employee":

        current_app.logger.warning(
            "Non-employee attempted leave application: employee_id=%s",
            session["user"]["id"]
        )

        return redirect(
            url_for("web.admin_dashboard")
        )

    return render_template(
        "leave_form.html",
        page="apply",
        user=session["user"]
    )


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@bp.route("/admin", methods=["GET"])
@login_required
def admin_dashboard():

    if session["user"]["role"] != "Admin":

        current_app.logger.warning(
            "Admin page access denied: employee_id=%s",
            session["user"]["id"]
        )

        return redirect(
            url_for("web.dashboard")
        )

    current_app.logger.info(
        "Admin dashboard accessed: employee_id=%s",
        session["user"]["id"]
    )

    return render_template(
        "admin_dashboard.html",
        page="admin",
        user=session["user"]
    )


# ==========================================
# LEAVE API PROXY
# ==========================================

@bp.route(
    "/proxy/leaves",
    methods=["GET", "POST"]
)
@bp.route(
    "/proxy/leaves/<int:leave_id>",
    methods=["GET", "PUT", "PATCH", "DELETE"]
)
@bp.route(
    "/proxy/leaves/<int:leave_id>/decision",
    methods=["PATCH"]
)
def proxy_leaves(leave_id=None):

    if not session.get("access_token"):

        current_app.logger.warning(
            "Unauthenticated API proxy access: path=%s",
            request.path
        )

        return jsonify({
            "message": "Please sign in again"
        }), 401

    path = "/api/leaves"

    if leave_id is not None:
        path += f"/{leave_id}"

    if request.path.endswith("/decision"):
        path += "/decision"

    payload = None

    if request.method in ("POST", "PUT", "PATCH"):

        payload = request.get_json(silent=True)

    data, status = api_call(
        request.method,
        path,
        payload=payload,
        params=request.args
    )

    if status in (401, 422):

        current_app.logger.warning(
            "Client API authentication expired: path=%s",
            path
        )

        session.clear()

        return jsonify({
            "message": "Session expired. Please log in again."
        }), 401

    if status == 503:

        current_app.logger.error(
            "Client API proxy unavailable: method=%s path=%s",
            request.method,
            path
        )

    elif status >= 400:

        current_app.logger.warning(
            "Client API request rejected: method=%s path=%s status=%s",
            request.method,
            path,
            status
        )

    elif request.method in ("POST", "PUT", "PATCH", "DELETE"):

        current_app.logger.info(
            "Client API operation successful: employee_id=%s method=%s path=%s",
            session.get("user", {}).get("id"),
            request.method,
            path
        )

    return jsonify(data), status