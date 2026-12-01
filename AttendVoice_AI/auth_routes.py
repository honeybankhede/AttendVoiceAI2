
from functools import wraps

from flask import Blueprint, request, jsonify
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from models import User

auth_bp = Blueprint("auth", __name__)


# LOGIN
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email and password are required."
        }), 400

    user = User.query.filter_by(email=email).first()

    if (
        not user
        or not user.is_active
        or not user.check_password(password)
    ):
        return jsonify({
            "status": "error",
            "message": "Invalid email or password."
        }), 401

    login_user(user, remember=False)

    return jsonify({
        "status": "success",
        "message": "Login successful.",
        "user": {
            "id": user.id,
            "name": user.full_name,
            "email": user.email,
            "role": user.role
        }
    }), 200


# LOGOUT
@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()

    return jsonify({
        "status": "success",
        "message": "Logged out successfully."
    }), 200


# CURRENT USER PROFILE
@auth_bp.route("/me", methods=["GET"])
@login_required
def current_profile():
    return jsonify({
        "status": "success",
        "user": {
            "id": current_user.id,
            "name": current_user.full_name,
            "email": current_user.email,
            "role": current_user.role
        }
    }), 200


# ROLE-BASED ACCESS CONTROL
def roles_required(*allowed_roles):

    def decorator(view_function):

        @wraps(view_function)
        @login_required
        def wrapper(*args, **kwargs):

            if current_user.role not in allowed_roles:
                return jsonify({
                    "status": "error",
                    "message": "You do not have permission."
                }), 403

            return view_function(*args, **kwargs)

        return wrapper

    return decorator


# ADMIN-ONLY TEST ROUTE
@auth_bp.route("/admin-check", methods=["GET"])
@roles_required("ADMIN")
def admin_check():
    return jsonify({
        "status": "success",
        "message": "Admin access verified."
    }), 200
