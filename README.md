# RevoShop Database

PostgreSQL schema, seed data and sample queries for the RevoShop store.
Tables: `users`, `categories`, `products`, `orders`, `order_items`.
All prices are in Indonesian Rupiah (IDR).

## Prerequisites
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

## Setup (Checkpoint 1 only)
1. Create the database (pgAdmin: right-click **Databases > Create > Database...**
   and name it `revoshop_db`, or use the command below):
   ```bash
   psql -h localhost -U postgres -c "CREATE DATABASE revoshop_db;"
   ```
2. Create the tables:
   ```bash
   psql -h localhost -U postgres -d revoshop_db -f schema.sql
   ```
3. Load the sample data:
   ```bash
   psql -h localhost -U postgres -d revoshop_db -f seed.sql
   ```
4. Run the example queries:
   ```bash
   psql -h localhost -U postgres -d revoshop_db -f queries.sql
   ```

`schema.sql` drops and recreates all tables, so re-running it (then `seed.sql`)
resets the database.

## Schema
![ERD](docs/erd.png)

| Table | Primary key | Foreign keys |
|---|---|---|
| users | user_id | - |
| categories | category_id | - |
| products | product_id | category_id -> categories |
| orders | order_id | user_id -> users |
| order_items | order_item_id | order_id -> orders, product_id -> products |

`order_items` is the junction table between orders and products (many-to-many).

## Design notes
- `order_items.unit_price` stores the price at the time of purchase, so later
  changes to `products.price` do not rewrite order history.
- `ON DELETE CASCADE` is only on `order_items.order_id`: a line item cannot exist
  without its order. `product_id` and `orders.user_id` have no cascade, so
  products or users with order history cannot be deleted by accident.


## Flask app (Checkpoint 2)

The Flask app uses the `revoshop_db` database from Checkpoint 1. In Checkpoint 2
the tables are created by Flask-Migrate migrations, so use an **empty**
`revoshop_db` and do not run `schema.sql` first.

> **Differences from Checkpoint 1:** the `users` table now follows the Checkpoint 2
> brief (`id`, `username`, `email`, `password_hash`, `created_at`, plus `role` added
> by migration) instead of `user_id`, `first_name`, `last_name` and `phone_number`.
> The other tables keep their Checkpoint 1 columns. The Schema section above shows
> the Checkpoint 1 design.

### Setup

First make sure an empty `revoshop_db` exists. If you don't have one yet, create it:
`psql -h localhost -U postgres -c "CREATE DATABASE revoshop_db;"`

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create your private settings file, then open `.env` and replace `your_password`
   with your own `postgres` password:
   ```bash
   cp .env.example .env
   ```
4. Create the tables with the migrations:
   ```bash
   flask --app run db upgrade
   ```
5. Load the sample data (the `psql` PATH note above applies):
   ```bash
   psql -h localhost -U postgres -d revoshop_db -f seed_app.sql
   ```
6. Start the app at http://127.0.0.1:5001:
   ```bash
   python run.py
   ```

### Routes
| Method | Path | Description |
|---|---|---|
| GET | `/products` | Hardcoded product list (JSON) |
| GET | `/products/<id>` | One hardcoded product, 404 if not found |
| POST | `/register` | Create a user (`username`, `email`, `password`) |
| GET | `/users/<id>` | Get a user by id, 404 if not found |

### Models and migrations
- Models in `app/models.py`: `User`, `Category`, `Product`, `Order` and the
  `order_items` association table (`db.Table`, many-to-many between orders and products).
- Migration history: `create initial tables`, then `add role column to users`.
  Check it with `flask --app run db history`.