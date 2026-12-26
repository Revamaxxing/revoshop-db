from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import (
    ACTIVE_ORDER_STATUSES,
    Category,
    Order,
    Product,
    order_items,
)
from app.validation import validate_product_data

products_bp = Blueprint("products", __name__)


@products_bp.route("/products", methods=["GET"])
def list_products():
    products = db.session.execute(
        select(Product).order_by(Product.product_id)
    ).scalars().all()
    return jsonify([product.to_dict() for product in products])


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product.to_dict())


@products_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True)
    clean, errors = validate_product_data(data)

    if not errors and db.session.get(Category, clean["category_id"]) is None:
        errors["category_id"] = "category_id does not exist"
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    product = Product(**clean)
    try:
        db.session.add(product)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not save the product"}), 500
    return jsonify(product.to_dict()), 201


@products_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True)
    clean, errors = validate_product_data(data, partial=True)

    if not errors and "category_id" in clean:
        if db.session.get(Category, clean["category_id"]) is None:
            errors["category_id"] = "category_id does not exist"
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    for field, value in clean.items():
        setattr(product, field, value)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not update the product"}), 500
    return jsonify(product.to_dict())


@products_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    statuses = db.session.execute(
        select(Order.status)
        .join(order_items, order_items.c.order_id == Order.order_id)
        .where(order_items.c.product_id == product_id)
    ).scalars().all()

    if any(status in ACTIVE_ORDER_STATUSES for status in statuses):
        return jsonify({"error": "Product has active orders"}), 409
    if statuses:
        return jsonify({"error": "Product is part of past orders"}), 409

    try:
        db.session.delete(product)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not delete the product"}), 500
    return jsonify({"message": "Product deleted"})