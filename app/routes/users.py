from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models import User

users_bp = Blueprint("users", __name__)


def get_text(data, field):
    """Return the field if it is text, otherwise an empty string."""
    value = data.get(field) if isinstance(data, dict) else None
    return value if isinstance(value, str) else ""


@users_bp.route("/users", methods=["POST"])
@users_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    username = get_text(data, "username").strip()
    email = get_text(data, "email").strip().lower()
    password = get_text(data, "password")

    missing = [
        name
        for name, value in (("username", username), ("email", email), ("password", password))
        if not value
    ]
    if missing:
        return jsonify({"error": "Missing required fields", "fields": missing}), 400
    if "@" not in email or len(username) > 50 or len(email) > 255:
        return jsonify({"error": "Invalid username or email"}), 400

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Username or email already exists"}), 409

    return jsonify(user.to_dict()), 201


@users_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    email = get_text(data, "email").strip().lower()
    password = get_text(data, "password")
    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    user = db.session.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()
    try:
        valid = user is not None and check_password_hash(user.password_hash, password)
    except ValueError:  # the sample users have fake password hashes
        valid = False
    if not valid:
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({"message": "Login successful", "user": user.to_dict()})


@users_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict())