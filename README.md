# RevoShop

RevoShop is a backend REST API for an online store, built with Flask and PostgreSQL.
It manages users, product categories, products and orders. All prices are in
Indonesian Rupiah (IDR).

## Features
- Create, read, update and delete products, categories and orders
- User registration and login, with hashed passwords
- Many-to-many relationship between orders and products through `order_items`
- Input validation with meaningful error messages
- Error handling with `try`/`except` around database writes
- Deletion guard: a product with active orders (pending, paid or shipped) cannot be
  deleted. Products in past orders are also kept, to preserve order history

## Technologies
Python, Flask, SQLAlchemy, Flask-Migrate, PostgreSQL, pgAdmin, pytest, Locust,
Gunicorn and python-dotenv.

## Project structure
```
app/            models, validation, error handlers
app/routes/     one file per module
config.py       settings read from .env
migrations/     database migrations
tests/          pytest tests
locustfile.py   load test
```

## How to run locally
You need Python 3.10 or newer and PostgreSQL 16 or newer.

1. Clone the repository:
   ```bash
   git clone https://github.com/Revamaxxing/revoshop-db.git
   cd revoshop-db
   ```
2. Create and activate a virtual environment, then install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Create an **empty** database called `revoshop_db` (do not run `schema.sql`):
   ```bash
   psql -h localhost -U postgres -c "CREATE DATABASE revoshop_db;"
   ```
4. Copy the example settings, then put your own PostgreSQL password in `.env`:
   ```bash
   cp .env.example .env
   ```
5. Create the tables and load the sample data.

   > ⚠️ **Warning:** `seed_app.sql` deletes all data in all five tables before adding the sample rows.
   ```bash
   flask --app run db upgrade
   psql -h localhost -U postgres -d revoshop_db -f seed_app.sql
   ```
6. Start the app at http://127.0.0.1:5001:
   ```bash
   python run.py
   ```

Or with the Flask command: `flask --app run run --port 5001`

If `psql` is not found, use its full path, for example
`/Library/PostgreSQL/18/bin/psql` on macOS.

The sample users cannot log in (their password hashes are placeholders). Register a
new user to try the login.

## API endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/health` | App and database status |
| POST | `/users` | Register (`username`, `email`, `password`); `/register` also works |
| GET | `/users/<id>` | Get a user |
| POST | `/auth/login` | Log in (`email`, `password`) |
| GET, POST | `/products` | List or create products |
| GET, PUT, DELETE | `/products/<id>` | Read, update or delete a product |
| GET, POST | `/categories` | List or create categories |
| GET, PUT, DELETE | `/categories/<id>` | Read (with products), update or delete a category |
| POST | `/orders` | Place an order (`user_id`, `shipping_address`, `items`) |
| GET | `/orders?user_id=<id>` | List a user's orders |
| GET, PUT, DELETE | `/orders/<id>` | Read (with items), update or delete an order |



## Testing
Run the category tests (they use a temporary SQLite database, not your data):
```bash
python -m pytest -v
```

Run the load test (50 to 200 users over 4 minutes, read requests only). Start the
server in one terminal:
```bash
gunicorn run:app --workers 4 --bind 127.0.0.1:5001
```
Then run Locust in a second terminal:
```bash
locust -f locustfile.py --host http://127.0.0.1:5001 --headless --html docs/locust_report.html
```
Local result: 14,825 requests, 0 failures, 8.6 ms average response time
([full report](docs/locust_report.html), download to view).

## Screenshots

### Products

**GET /products: list all products (200)**

<img src="docs/screenshots/products-00a-list-200.png" alt="GET /products: list all products (200)" width="600">

**GET /products/1: get one product (200)**

<img src="docs/screenshots/products-00b-get-200.png" alt="GET /products/1: get one product (200)" width="600">

**POST /products: create a product (201)**

<img src="docs/screenshots/products-01-post-201.png" alt="POST /products: create a product (201)" width="600">

**POST /products: negative price rejected (400)**

<img src="docs/screenshots/products-02-post-400.png" alt="POST /products: negative price rejected (400)" width="600">

**PUT /products/7: update a product (200)**

<img src="docs/screenshots/products-03-put-200.png" alt="PUT /products/7: update a product (200)" width="600">

**PUT /products/7: negative price rejected (400)**

<img src="docs/screenshots/products-04-put-400.png" alt="PUT /products/7: negative price rejected (400)" width="600">

**DELETE /products/1: blocked by active orders (409)**

<img src="docs/screenshots/products-05-delete-409.png" alt="DELETE /products/1: blocked by active orders (409)" width="600">

**DELETE /products/7: delete a product (200)**

<img src="docs/screenshots/products-06-delete-200.png" alt="DELETE /products/7: delete a product (200)" width="600">

### Categories

**GET /categories/2: category with its products (200)**

<img src="docs/screenshots/categories-01-get-200.png" alt="GET /categories/2: category with its products (200)" width="600">

**POST /categories: create a category (201)**

<img src="docs/screenshots/categories-02-post-201.png" alt="POST /categories: create a category (201)" width="600">

**PUT /categories/5: update a category (200)**

<img src="docs/screenshots/categories-03-put-200.png" alt="PUT /categories/5: update a category (200)" width="600">

**DELETE /categories/5: delete a category (200)**

<img src="docs/screenshots/categories-04-delete-200.png" alt="DELETE /categories/5: delete a category (200)" width="600">

**DELETE /categories/2: blocked, still has products (409)**

<img src="docs/screenshots/categories-05-delete-409.png" alt="DELETE /categories/2: blocked, still has products (409)" width="600">

### Users and login

**POST /users: register a user (201)**

<img src="docs/screenshots/users-01-register-201.png" alt="POST /users: register a user (201)" width="600">

**POST /auth/login: successful login (200)**

<img src="docs/screenshots/users-02-login-200.png" alt="POST /auth/login: successful login (200)" width="600">

**POST /auth/login: wrong password (401)**

<img src="docs/screenshots/users-03-login-401.png" alt="POST /auth/login: wrong password (401)" width="600">

### Orders

**POST /orders: place an order (201)**

<img src="docs/screenshots/orders-01-post-201.png" alt="POST /orders: place an order (201)" width="600">

**GET /orders?user_id=1: list a user’s orders (200)**

<img src="docs/screenshots/orders-02-list-200.png" alt="GET /orders?user_id=1: list a user’s orders (200)" width="600">

**GET /orders/5: order with items and total (200)**

<img src="docs/screenshots/orders-03-get-200.png" alt="GET /orders/5: order with items and total (200)" width="600">

**PUT /orders/5: update the status (200)**

<img src="docs/screenshots/orders-04-put-200.png" alt="PUT /orders/5: update the status (200)" width="600">

**DELETE /orders/5: delete an order (200)**

<img src="docs/screenshots/orders-05-delete-200.png" alt="DELETE /orders/5: delete an order (200)" width="600">

### Testing

**pytest: 13 category tests passed**

<img src="docs/screenshots/testing-01-pytest.png" alt="pytest: 13 category tests passed" width="600">

**Locust: final totals, 0 failures**

<img src="docs/screenshots/testing-02-locust-summary.png" alt="Locust: final totals, 0 failures" width="600">

**Locust report: 14,825 requests, 0 failures**

<img src="docs/screenshots/testing-03-locust-report.png" alt="Locust report: 14,825 requests, 0 failures" width="600">

**Locust charts: 50 to 200 users with no failures**

<img src="docs/screenshots/testing-04-locust-charts.png" alt="Locust charts: 50 to 200 users with no failures" width="600">

### Database

**pgAdmin: tables in revoshop_db**

<img src="docs/screenshots/database-01-pgadmin-tables.png" alt="pgAdmin: tables in revoshop_db" width="600">

## Archive: Checkpoint 1 database design

> **Note:** `schema.sql`, `seed.sql` and `queries.sql` are an archive from Checkpoint 1 and do not match the current database. Do not run them on the app's database.


The original SQL design. The Flask app's `users` table differs: it has `id`,
`username`, `email`, `password_hash`, `role` and `created_at`.

### Prerequisites
- PostgreSQL 16+ (developed on 18)
- pgAdmin 4 (optional, for the GUI)
- Python 3.10 or newer

> **Note: `psql` may not be on your PATH.** If you see `psql: command not found`,
> call it with its full path or add its folder to your PATH:
> - macOS (EDB installer): `/Library/PostgreSQL/18/bin/psql`
> - macOS (Homebrew): `/opt/homebrew/opt/postgresql@16/bin/psql`
> - Windows: `C:\Program Files\PostgreSQL\18\bin\psql.exe`
> - Linux (apt): normally already on PATH
>
> The commands below use plain `psql`; replace it with the full path if needed.

### Setup (Checkpoint 1 SQL scripts only)
1. Create the database (pgAdmin: right-click **Databases > Create > Database...**
   and name it `revoshop_cp1`, or use the command below):
   ```bash
   psql -h localhost -U postgres -c "CREATE DATABASE revoshop_cp1;"
   ```
2. Create the tables:
   ```bash
   psql -h localhost -U postgres -d revoshop_cp1 -f schema.sql
   ```
3. Load the sample data:
   ```bash
   psql -h localhost -U postgres -d revoshop_cp1 -f seed.sql
   ```
4. Run the example queries:
   ```bash
   psql -h localhost -U postgres -d revoshop_cp1 -f queries.sql
   ```

`schema.sql` drops and recreates all tables, so re-running it (then `seed.sql`)
resets the database.

### Schema
![ERD](docs/erd.png)

| Table | Primary key | Foreign keys |
|---|---|---|
| users | user_id | - |
| categories | category_id | - |
| products | product_id | category_id -> categories |
| orders | order_id | user_id -> users |
| order_items | order_item_id | order_id -> orders, product_id -> products |

`order_items` is the junction table between orders and products (many-to-many).

### Design notes
- `order_items.unit_price` stores the price at the time of purchase, so later
  changes to `products.price` do not rewrite order history.
- `ON DELETE CASCADE` is only on `order_items.order_id`: a line item cannot exist
  without its order. `product_id` and `orders.user_id` have no cascade, so
  products or users with order history cannot be deleted by accident.
