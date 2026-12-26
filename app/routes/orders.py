from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import Order, Product, User, order_items

orders_bp = Blueprint("orders", __name__)

STATUSES = ("pending", "paid", "shipped", "delivered", "cancelled")


def is_positive_int(value):
    return type(value) is int and value > 0


def fail(message, code=400):
    return jsonify({"error": message}), code


@orders_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return fail("Request body must be a JSON object")

    user_id = data.get("user_id")
    address = data.get("shipping_address")
    items = data.get("items")
    if not is_positive_int(user_id) or db.session.get(User, user_id) is None:
        return fail("A valid user_id is required")
    if not isinstance(address, str) or not address.strip():
        return fail("shipping_address is required")
    if not isinstance(items, list) or not items:
        return fail("items must be a non-empty list")

    rows = {}
    for item in items:
        if not isinstance(item, dict):
            return fail("Each item needs product_id and quantity")
        product_id = item.get("product_id")
        quantity = item.get("quantity")
        if not is_positive_int(product_id) or not is_positive_int(quantity):
            return fail("product_id and quantity must be positive whole numbers")
        if product_id in rows:
            return fail("Each product can appear only once")
        product = db.session.get(Product, product_id)
        if product is None:
            return fail(f"Product {product_id} does not exist")
        rows[product_id] = {"quantity": quantity, "unit_price": product.price}

    order = Order(user_id=user_id, shipping_address=address.strip())
    try:
        db.session.add(order)
        db.session.flush()
        for product_id, row in rows.items():
            db.session.execute(
                order_items.insert().values(
                    order_id=order.order_id, product_id=product_id, **row
                )
            )
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return fail("Could not save the order", 500)
    return jsonify(order.to_dict(include_items=True)), 201


@orders_bp.route("/orders", methods=["GET"])
def list_orders():
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return fail("user_id is required, for example /orders?user_id=1")
    orders = db.session.execute(
        select(Order).where(Order.user_id == user_id).order_by(Order.order_id)
    ).scalars().all()
    return jsonify([order.to_dict() for order in orders])


@orders_bp.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return fail("Order not found", 404)
    return jsonify(order.to_dict(include_items=True))


@orders_bp.route("/orders/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return fail("Order not found", 404)

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not ({"status", "shipping_address"} & set(data)):
        return fail("Send status or shipping_address")
    if "status" in data and data["status"] not in STATUSES:
        return fail("status must be one of: " + ", ".join(STATUSES))
    if "shipping_address" in data:
        address = data["shipping_address"]
        if not isinstance(address, str) or not address.strip():
            return fail("shipping_address must be non-empty text")
        order.shipping_address = address.strip()
    if "status" in data:
        order.status = data["status"]

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return fail("Could not update the order", 500)
    return jsonify(order.to_dict(include_items=True))


@orders_bp.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return fail("Order not found", 404)
    try:
        db.session.delete(order)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return fail("Could not delete the order", 500)
    return jsonify({"message": "Order deleted"})