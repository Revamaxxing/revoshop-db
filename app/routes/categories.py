from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import Category

categories_bp = Blueprint("categories", __name__)


def check_category(data, category_id=None):
    """Return (clean_data, error_message). category_id is set for updates."""
    if not isinstance(data, dict) or not data:
        return {}, "Request body must be a non-empty JSON object"

    clean = {}
    if category_id is None or "category_name" in data:
        name = data.get("category_name")
        if not isinstance(name, str) or not name.strip():
            return {}, "category_name is required"
        name = name.strip()
        if len(name) > 100:
            return {}, "category_name must be at most 100 characters"
        existing = db.session.execute(
            select(Category).where(Category.category_name == name)
        ).scalar_one_or_none()
        if existing and existing.category_id != category_id:
            return {}, "category_name already exists"
        clean["category_name"] = name

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return {}, "description must be text"
        clean["description"] = description

    if not clean:
        return {}, "Send category_name or description"
    return clean, None


@categories_bp.route("/categories", methods=["GET"])
def list_categories():
    categories = db.session.execute(
        select(Category).order_by(Category.category_id)
    ).scalars().all()
    return jsonify([category.to_dict() for category in categories])


@categories_bp.route("/categories/<int:category_id>", methods=["GET"])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404
    return jsonify(category.to_dict(include_products=True))


@categories_bp.route("/categories", methods=["POST"])
def create_category():
    clean, error = check_category(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400

    category = Category(**clean)
    try:
        db.session.add(category)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not save the category"}), 500
    return jsonify(category.to_dict()), 201


@categories_bp.route("/categories/<int:category_id>", methods=["PUT"])
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    clean, error = check_category(request.get_json(silent=True), category_id)
    if error:
        return jsonify({"error": error}), 400

    for field, value in clean.items():
        setattr(category, field, value)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not update the category"}), 500
    return jsonify(category.to_dict())


@categories_bp.route("/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404
    if category.products:
        return jsonify({"error": "Category still has products"}), 409

    try:
        db.session.delete(category)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not delete the category"}), 500
    return jsonify({"message": "Category deleted"})