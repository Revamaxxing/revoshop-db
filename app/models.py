from datetime import datetime, timezone

from app.extensions import db

# Orders in these statuses are still "active": products in them cannot be deleted.
ACTIVE_ORDER_STATUSES = ("pending", "paid", "shipped")


def utcnow():
    return datetime.now(timezone.utc)


# Association table for the many-to-many link between orders and products.
# It also carries quantity and the price at the time of purchase.
order_items = db.Table(
    "order_items",
    db.Column(
        "order_id",
        db.Integer,
        db.ForeignKey("orders.order_id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "product_id",
        db.Integer,
        db.ForeignKey("products.product_id"),
        primary_key=True,
    ),
    db.Column("quantity", db.Integer, nullable=False, default=1),
    db.Column("unit_price", db.Numeric(10, 2), nullable=False),
    db.CheckConstraint("quantity > 0", name="ck_order_items_quantity_positive"),
    db.CheckConstraint("unit_price >= 0", name="ck_order_items_unit_price_nonneg"),
)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, server_default="customer")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    orders = db.relationship("Order", back_populates="user")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat(),
        }


class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)

    products = db.relationship("Product", back_populates="category")

    def to_dict(self, include_products=False):
        data = {
            "category_id": self.category_id,
            "category_name": self.category_name,
            "description": self.description,
        }
        if include_products:
            data["products"] = [product.to_dict() for product in self.products]
        return data


class Product(db.Model):
    __tablename__ = "products"

    product_id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.category_id"), nullable=False
    )
    product_name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        db.CheckConstraint("price >= 0", name="ck_products_price_nonneg"),
        db.CheckConstraint("stock_quantity >= 0", name="ck_products_stock_nonneg"),
    )

    category = db.relationship("Category", back_populates="products")
    orders = db.relationship("Order", secondary=order_items, back_populates="products")

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "category_id": self.category_id,
            "product_name": self.product_name,
            "description": self.description,
            "price": float(self.price),
            "stock_quantity": self.stock_quantity,
            "created_at": self.created_at.isoformat(),
        }


class Order(db.Model):
    __tablename__ = "orders"

    order_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    order_date = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    status = db.Column(db.String(20), nullable=False, default="pending")
    shipping_address = db.Column(db.Text, nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled')",
            name="ck_orders_status",
        ),
    )

    user = db.relationship("User", back_populates="orders")
    products = db.relationship(
        "Product", secondary=order_items, back_populates="orders"
    )

    def to_dict(self, include_items=False):
        data = {
            "order_id": self.order_id,
            "user_id": self.user_id,
            "order_date": self.order_date.isoformat(),
            "status": self.status,
            "shipping_address": self.shipping_address,
        }
        if include_items:
            rows = db.session.execute(
                db.select(
                    Product.product_id,
                    Product.product_name,
                    order_items.c.quantity,
                    order_items.c.unit_price,
                )
                .join(order_items, order_items.c.product_id == Product.product_id)
                .where(order_items.c.order_id == self.order_id)
                .order_by(Product.product_id)
            ).all()
            items = [
                {
                    "product_id": row.product_id,
                    "product_name": row.product_name,
                    "quantity": row.quantity,
                    "unit_price": float(row.unit_price),
                    "line_total": float(row.unit_price * row.quantity),
                }
                for row in rows
            ]
            data["items"] = items
            data["total"] = sum(item["line_total"] for item in items)
        return data