from decimal import Decimal, InvalidOperation

MAX_NAME_LENGTH = 150


def _is_whole_number(value):
    # bool is a subclass of int in Python, so exclude it explicitly
    return isinstance(value, int) and not isinstance(value, bool)


def validate_product_data(data, partial=False):
    """Check the input for creating or updating a product.

    Returns (clean_data, errors). If errors is empty, clean_data is safe to save.
    partial=True is for PUT: only the fields that were sent are checked.
    """
    if not isinstance(data, dict) or not data:
        return {}, {"body": "Request body must be a non-empty JSON object"}

    errors = {}
    clean = {}

    if not partial:
        for field in ("product_name", "price", "category_id"):
            if data.get(field) in (None, ""):
                errors[field] = f"{field} is required"

    if "product_name" in data and "product_name" not in errors:
        name = data["product_name"]
        if not isinstance(name, str) or not name.strip():
            errors["product_name"] = "product_name must be non-empty text"
        elif len(name.strip()) > MAX_NAME_LENGTH:
            errors["product_name"] = (
                f"product_name must be at most {MAX_NAME_LENGTH} characters"
            )
        else:
            clean["product_name"] = name.strip()

    if "price" in data and "price" not in errors:
        raw = data["price"]
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            errors["price"] = "price must be a number"
        else:
            try:
                price = Decimal(str(raw))
            except InvalidOperation:
                price = None
            if price is None or not price.is_finite():
                errors["price"] = "price must be a number"
            elif price < 0:
                errors["price"] = "price must not be negative"
            elif price.as_tuple().exponent < -2:
                errors["price"] = "price can have at most 2 decimal places"
            elif price >= Decimal("100000000"):
                errors["price"] = "price is too large"
            else:
                clean["price"] = price

    if "category_id" in data and "category_id" not in errors:
        category_id = data["category_id"]
        if not _is_whole_number(category_id) or category_id < 1:
            errors["category_id"] = "category_id must be a positive whole number"
        else:
            clean["category_id"] = category_id

    if "stock_quantity" in data:
        stock = data["stock_quantity"]
        if not _is_whole_number(stock) or stock < 0:
            errors["stock_quantity"] = "stock_quantity must be a whole number, 0 or more"
        else:
            clean["stock_quantity"] = stock
    elif not partial:
        clean["stock_quantity"] = 0

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            errors["description"] = "description must be text"
        else:
            clean["description"] = description.strip() if description else None

    if partial and not clean and not errors:
        errors["body"] = (
            "Send at least one of: product_name, price, category_id, "
            "stock_quantity, description"
        )

    return clean, errors