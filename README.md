# SOLEH AUTOS — Car Dealership E-Commerce Website

A modern luxury car showroom built with **FastAPI**, **PostgreSQL (Docker)**, **SQLAlchemy + Alembic**, **Tailwind CSS** (`pytailwindcss`), and **vanilla HTML/JavaScript** with **bcrypt + JWT HTTP-only cookie** authentication.

## Project Structure

- `main.py` — FastAPI application, HTML page routes, auth/cart/order/admin APIs
- `models.py` — SQLAlchemy models (`users`, `cars`, `car_images`, `cart_items`, `orders`, `order_items`)
- `database.py` — PostgreSQL engine & session setup
- `auth.py` — bcrypt hashing, `@gmail.com` & password strength validation, JWT HTTP-only cookie helpers
- `seed.py` — Seeds 8 cars with image links, `admin@gmail.com` (`Admin@123`), and `user@gmail.com` (`User@123`)
- `alembic/` — Alembic database migrations
- `templates/` — Plain HTML pages (`login.html`, `shop.html`, `car.html`, `cart.html`, `orders.html`, `dashboard.html`, `admin-orders.html`, `admin-cars.html`)
- `static/css/input.css` & `static/css/output.css` — Tailwind CSS input and compiled output
- `static/js/app.js` — Shared navbar, auth/validation helpers, and `fetch` wrapper

## Quick Start

1. **Configure environment variables** (already provided in `.env`, edit `ADMIN_CODE` / `JWT_SECRET` as needed):
   - `DATABASE_URL=postgresql://admin:admin123@localhost:5432/car_store`
   - `ADMIN_CODE=SOLEH2026`

2. **Run the project**:

```bash
docker compose up -d
uv sync
uv run alembic upgrade head
uv run python seed.py
uv run tailwindcss -i static/css/input.css -o static/css/output.css --minify
uv run uvicorn main:app --reload
# or
uv run fastapi dev
```

3. **Open in browser**:
   - Visit `http://localhost:8000` (or open `index.html` via VS Code Live Server / browser while the backend is running)
   - Seeded Customer: `user@gmail.com` / `User@123` (Role: **User**)
   - Seeded Admin: `admin@gmail.com` / `Admin@123` (Role: **Admin**)
   - Admin Sign Up Secret Code: `SOLEH2026` (from `.env` `ADMIN_CODE`)

## DBeaver Connection

Connect DBeaver to the PostgreSQL container using:
- **Host:** `localhost`
- **Port:** `5432`
- **Database:** `car_store`
- **Username:** `admin`
- **Password:** `admin123`

> **Note for Windows users:** If you already have a local Windows PostgreSQL service running on port `5432`, stop that service (e.g. `postgresql-x64-18` in `services.msc`) before connecting so `localhost:5432` routes to the `car_store_db` Docker container.
