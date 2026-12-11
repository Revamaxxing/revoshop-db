from flask import Blueprint, jsonify

products_bp = Blueprint("products", __name__)

PRODUCTS = [
    {"id": 1, "name": "Wireless Earbuds", "price": 459000, "category": "Electronics"},
    {"id": 2, "name": "Mechanical Keyboard", "price": 790000, "category": "Electronics"},
    {"id": 3, "name": "SQL for Beginners", "price": 249000, "category": "Books"},
    {"id": 4, "name": "Running Shoes", "price": 690000, "category": "Fashion"},
    {"id": 5, "name": "Yoga Mat", "price": 187500, "category": "Sports"},
]


@products_bp.route("/products", methods=["GET"])
def list_products():
    return jsonify(PRODUCTS)


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    for product in PRODUCTS:
        if product["id"] == product_id:
            return jsonify(product)
    return jsonify({"error": "Product not found"}), 404