from flask import Blueprint, jsonify
from sqlalchemy import select

from app.extensions import db
from app.models import Product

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