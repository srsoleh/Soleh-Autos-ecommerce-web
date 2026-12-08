import re
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from auth import (
    ADMIN_CODE,
    clear_auth_cookie,
    create_access_token,
    get_current_user,
    get_optional_user,
    hash_password,
    require_admin,
    set_auth_cookie,
    validate_gmail,
    validate_password_strength,
    verify_password,
)
from database import get_db
from models import Car, CarImage, CartItem, Order, OrderItem, User

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="SOLEH AUTOS Car Dealership")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def no_cache_static_html(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/static/") or request.url.path.endswith(".html") or request.url.path == "/":
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


# ---------- Pydantic Schemas ----------

class SignupRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str
    password: str
    role: str = "USER"
    admin_code: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str
    role: str = "USER"


class CartAddRequest(BaseModel):
    car_id: int
    quantity: int = Field(1, ge=1, le=20)


class CartUpdateRequest(BaseModel):
    quantity: int = Field(..., ge=1, le=20)


class CheckoutRequest(BaseModel):
    address: str = Field(..., min_length=5, max_length=500)
    phone: str = Field(..., min_length=6, max_length=50)


class OrderStatusRequest(BaseModel):
    status: str


class CarStockRequest(BaseModel):
    in_stock: bool
    stock: Optional[int] = Field(None, ge=0)


class CarWriteRequest(BaseModel):
    brand: str = Field(..., min_length=1, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)
    year: int = Field(..., ge=1900, le=2030)
    price: float = Field(..., gt=0)
    fuel_type: str = Field(..., min_length=1, max_length=50)
    description: str = Field("", max_length=2000)
    stock: int = Field(..., ge=0)
    image_urls: list[str] = Field(default_factory=list)


# ---------- Serializers ----------

def serialize_car(car: Car) -> dict:
    return {
        "id": car.id,
        "brand": car.brand,
        "model": car.model,
        "year": car.year,
        "price": float(car.price),
        "fuel_type": car.fuel_type,
        "description": car.description,
        "stock": car.stock,
        "images": [{"id": img.id, "image_url": img.image_url} for img in car.images],
    }


def serialize_order(order: Order) -> dict:
    return {
        "id": order.id,
        "user_id": order.user_id,
        "user_name": order.user.name if order.user else "",
        "user_email": order.user.email if order.user else "",
        "total": float(order.total),
        "status": order.status,
        "address": order.address,
        "phone": order.phone,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "id": item.id,
                "car_id": item.car_id,
                "brand": item.car.brand if item.car else "Deleted",
                "model": item.car.model if item.car else "Vehicle",
                "year": item.car.year if item.car else None,
                "image_url": (
                    item.car.images[0].image_url
                    if item.car and item.car.images
                    else ""
                ),
                "quantity": item.quantity,
                "price": float(item.price),
            }
            for item in order.items
        ],
    }


# ---------- HTML Page Routes ----------

def _serve_page(filename: str) -> FileResponse:
    return FileResponse(TEMPLATES_DIR / filename, media_type="text/html")


def _forbidden_page() -> HTMLResponse:
    html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>403 Forbidden - SOLEH AUTOS</title>
  <link rel="stylesheet" href="/static/css/output.css" />
</head>
<body class="min-h-screen bg-[#0b111e] text-white flex items-center justify-center p-6">
  <div class="max-w-md w-full bg-[#131b2e] border border-white/10 rounded-xl p-8 text-center">
    <p class="text-xs uppercase tracking-widest text-sky-400 mb-2">403 Forbidden</p>
    <h1 class="text-2xl font-bold mb-3">Admin Access Required</h1>
    <p class="text-sm text-slate-300 mb-6">Your account does not have permission to open admin pages.</p>
    <a href="/shop.html" class="inline-block px-6 py-2.5 rounded-lg border border-white/40 text-sm font-medium hover:bg-white hover:text-[#0b111e] transition">
      Back to Showroom
    </a>
  </div>
</body>
</html>"""
    return HTMLResponse(content=html, status_code=status.HTTP_403_FORBIDDEN)


@app.get("/")
@app.get("/index.html")
@app.get("/login.html")
def page_login():
    return _serve_page("login.html")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.get("/shop.html")
def page_shop(user: Optional[User] = Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/login.html", status_code=status.HTTP_303_SEE_OTHER)
    return _serve_page("shop.html")


@app.get("/car.html")
def page_car(user: Optional[User] = Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/login.html", status_code=status.HTTP_303_SEE_OTHER)
    return _serve_page("car.html")


@app.get("/cart.html")
def page_cart(user: Optional[User] = Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/login.html", status_code=status.HTTP_303_SEE_OTHER)
    return _serve_page("cart.html")


@app.get("/orders.html")
def page_orders(user: Optional[User] = Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/login.html", status_code=status.HTTP_303_SEE_OTHER)
    return _serve_page("orders.html")


@app.get("/dashboard.html")
def page_dashboard(user: Optional[User] = Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/login.html", status_code=status.HTTP_303_SEE_OTHER)
    if user.role != "ADMIN":
        return _forbidden_page()
    return _serve_page("dashboard.html")


@app.get("/admin-orders.html")
def page_admin_orders(user: Optional[User] = Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/login.html", status_code=status.HTTP_303_SEE_OTHER)
    if user.role != "ADMIN":
        return _forbidden_page()
    return _serve_page("admin-orders.html")


@app.get("/admin-cars.html")
def page_admin_cars(user: Optional[User] = Depends(get_optional_user)):
    if not user:
        return RedirectResponse(url="/login.html", status_code=status.HTTP_303_SEE_OTHER)
    if user.role != "ADMIN":
        return _forbidden_page()
    return _serve_page("admin-cars.html")


# ---------- Auth API ----------

@app.post("/api/auth/signup", status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, response: Response, db: Session = Depends(get_db)):
    name = payload.name.strip()
    if len(name) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Full name must be at least 2 characters.",
        )

    email = validate_gmail(payload.email)
    validate_password_strength(payload.password)

    role = payload.role.strip().upper()
    if role not in ("USER", "ADMIN"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be USER or ADMIN.",
        )

    if role == "ADMIN":
        if not payload.admin_code or payload.admin_code != ADMIN_CODE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid admin secret code.",
            )

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this @gmail.com address already exists.",
        )

    user = User(
        name=name,
        email=email,
        password_hash=hash_password(payload.password),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user)
    set_auth_cookie(response, token)
    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
        },
        "redirect": "/dashboard.html" if user.role == "ADMIN" else "/shop.html",
    }


@app.post("/api/auth/login")
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    email = validate_gmail(payload.email)
    validate_password_strength(payload.password)

    role = payload.role.strip().upper()
    if role not in ("USER", "ADMIN"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be USER or ADMIN.",
        )

    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if user.role != role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"This account is registered as {user.role}. Please select the {user.role} role to log in.",
        )

    token = create_access_token(user)
    set_auth_cookie(response, token)
    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
        },
        "redirect": "/dashboard.html" if user.role == "ADMIN" else "/shop.html",
    }


@app.post("/api/auth/logout")
def logout(response: Response):
    clear_auth_cookie(response)
    return {"message": "Logged out successfully."}


@app.get("/api/auth/me")
def me(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
    }


# ---------- Public / Showroom Car APIs ----------

@app.get("/api/cars")
def list_cars(
    fuel_type: Optional[str] = None,
    search: Optional[str] = None,
    in_stock: Optional[bool] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = db.query(Car).options(joinedload(Car.images))
    if fuel_type and fuel_type.lower() != "all":
        query = query.filter(Car.fuel_type.ilike(fuel_type))
    if in_stock:
        query = query.filter(Car.stock > 0)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            (Car.brand.ilike(term)) | (Car.model.ilike(term))
        )
    cars = query.order_by(Car.id.asc()).all()
    return [serialize_car(c) for c in cars]


@app.get("/api/cars/{car_id}")
def get_car(
    car_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    car = (
        db.query(Car)
        .options(joinedload(Car.images))
        .filter(Car.id == car_id)
        .first()
    )
    if not car:
        raise HTTPException(status_code=404, detail="Car not found.")
    return serialize_car(car)


# ---------- Cart APIs ----------

@app.get("/api/cart")
def get_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    items = (
        db.query(CartItem)
        .options(joinedload(CartItem.car).joinedload(Car.images))
        .filter(CartItem.user_id == user.id)
        .order_by(CartItem.id.asc())
        .all()
    )
    result = []
    total = 0.0
    for item in items:
        subtotal = float(item.car.price) * item.quantity
        total += subtotal
        result.append(
            {
                "id": item.id,
                "car_id": item.car_id,
                "quantity": item.quantity,
                "subtotal": subtotal,
                "car": serialize_car(item.car),
            }
        )
    return {"items": result, "total": total}


@app.post("/api/cart", status_code=status.HTTP_201_CREATED)
def add_to_cart(
    payload: CartAddRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    car = db.query(Car).filter(Car.id == payload.car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found.")
    if car.stock <= 0:
        raise HTTPException(status_code=400, detail="This vehicle is out of stock.")

    item = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id, CartItem.car_id == payload.car_id)
        .first()
    )
    new_qty = (item.quantity if item else 0) + payload.quantity
    if new_qty > car.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {car.stock} unit(s) available in stock.",
        )

    if item:
        item.quantity = new_qty
    else:
        item = CartItem(user_id=user.id, car_id=payload.car_id, quantity=payload.quantity)
        db.add(item)

    db.commit()
    db.refresh(item)
    return {"id": item.id, "car_id": item.car_id, "quantity": item.quantity}


@app.put("/api/cart/{item_id}")
def update_cart_item(
    item_id: int,
    payload: CartUpdateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = (
        db.query(CartItem)
        .options(joinedload(CartItem.car))
        .filter(CartItem.id == item_id, CartItem.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")
    if payload.quantity > item.car.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {item.car.stock} unit(s) available in stock.",
        )
    item.quantity = payload.quantity
    db.commit()
    return {"id": item.id, "quantity": item.quantity}


@app.delete("/api/cart/{item_id}")
def remove_cart_item(
    item_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")
    db.delete(item)
    db.commit()
    return {"message": "Item removed from cart."}


# ---------- Customer Orders APIs ----------

@app.post("/api/orders", status_code=status.HTTP_201_CREATED)
def place_order(
    payload: CheckoutRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cart_items = (
        db.query(CartItem)
        .options(joinedload(CartItem.car))
        .filter(CartItem.user_id == user.id)
        .all()
    )
    if not cart_items:
        raise HTTPException(status_code=400, detail="Your cart is empty.")

    total = 0.0
    for item in cart_items:
        if item.car.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {item.car.brand} {item.car.model}.",
            )
        total += float(item.car.price) * item.quantity

    address = payload.address.strip()
    phone_cleaned = re.sub(r"[\s\-()]", "", payload.phone.strip())
    if not re.match(r"^(\+92|92|0)(3\d{9}|[2-9]\d{8,9})$", phone_cleaned):
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid Pakistan phone number (e.g. 0300-1234567 or +92 300 1234567).",
        )

    order = Order(
        user_id=user.id,
        total=total,
        status="PENDING",
        address=address,
        phone=payload.phone.strip(),
    )
    db.add(order)
    db.flush()

    for item in cart_items:
        db.add(
            OrderItem(
                order_id=order.id,
                car_id=item.car_id,
                quantity=item.quantity,
                price=float(item.car.price),
            )
        )
        item.car.stock -= item.quantity
        db.delete(item)

    db.commit()

    created = (
        db.query(Order)
        .options(
            joinedload(Order.user),
            joinedload(Order.items).joinedload(OrderItem.car).joinedload(Car.images),
        )
        .filter(Order.id == order.id)
        .first()
    )
    return serialize_order(created)


@app.get("/api/orders")
def list_my_orders(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    orders = (
        db.query(Order)
        .options(
            joinedload(Order.user),
            joinedload(Order.items).joinedload(OrderItem.car).joinedload(Car.images),
        )
        .filter(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return [serialize_order(o) for o in orders]


# ---------- Admin APIs ----------

@app.get("/api/admin/stats")
def admin_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    orders = db.query(Order).all()
    total_orders = len(orders)
    pending = sum(1 for o in orders if o.status == "PENDING")
    confirmed = sum(1 for o in orders if o.status == "CONFIRMED")
    paid = sum(1 for o in orders if o.status == "PAID")
    delivered = sum(1 for o in orders if o.status == "DELIVERED")
    cancelled = sum(1 for o in orders if o.status == "CANCELLED")
    revenue = sum(
        float(o.total)
        for o in orders
        if o.status in ("CONFIRMED", "PAID", "DELIVERED")
    )
    total_cars = db.query(Car).count()
    return {
        "total_orders": total_orders,
        "pending_orders": pending,
        "confirmed_orders": confirmed,
        "paid_orders": paid,
        "delivered_orders": delivered,
        "cancelled_orders": cancelled,
        "revenue": revenue,
        "total_cars": total_cars,
    }


@app.get("/api/admin/orders")
def admin_list_orders(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    orders = (
        db.query(Order)
        .options(
            joinedload(Order.user),
            joinedload(Order.items).joinedload(OrderItem.car).joinedload(Car.images),
        )
        .order_by(Order.created_at.desc())
        .all()
    )
    return [serialize_order(o) for o in orders]


@app.put("/api/admin/orders/{order_id}")
def admin_update_order_status(
    order_id: int,
    payload: OrderStatusRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    new_status = payload.status.strip().upper()
    allowed_statuses = ("PENDING", "CONFIRMED", "PAID", "DELIVERED", "CANCELLED")
    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Status must be PENDING, CONFIRMED, PAID, DELIVERED, or CANCELLED.",
        )

    order = (
        db.query(Order)
        .options(
            joinedload(Order.user),
            joinedload(Order.items).joinedload(OrderItem.car).joinedload(Car.images),
        )
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")

    order.status = new_status
    db.commit()
    db.refresh(order)
    return serialize_order(order)


@app.post("/api/admin/cars", status_code=status.HTTP_201_CREATED)
def admin_create_car(
    payload: CarWriteRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    car = Car(
        brand=payload.brand.strip(),
        model=payload.model.strip(),
        year=payload.year,
        price=payload.price,
        fuel_type=payload.fuel_type.strip(),
        description=payload.description.strip(),
        stock=payload.stock,
    )
    for raw_url in payload.image_urls:
        url = raw_url.strip()
        if url:
            car.images.append(CarImage(image_url=url))

    db.add(car)
    db.commit()
    db.refresh(car)
    return serialize_car(car)


@app.put("/api/admin/cars/{car_id}")
def admin_update_car(
    car_id: int,
    payload: CarWriteRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    car = (
        db.query(Car)
        .options(joinedload(Car.images))
        .filter(Car.id == car_id)
        .first()
    )
    if not car:
        raise HTTPException(status_code=404, detail="Car not found.")

    car.brand = payload.brand.strip()
    car.model = payload.model.strip()
    car.year = payload.year
    car.price = payload.price
    car.fuel_type = payload.fuel_type.strip()
    car.description = payload.description.strip()
    car.stock = payload.stock

    car.images.clear()
    db.flush()
    for raw_url in payload.image_urls:
        url = raw_url.strip()
        if url:
            car.images.append(CarImage(image_url=url))

    db.commit()
    db.refresh(car)
    return serialize_car(car)


@app.patch("/api/admin/cars/{car_id}/stock")
def admin_toggle_car_stock(
    car_id: int,
    payload: CarStockRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    car = (
        db.query(Car)
        .options(joinedload(Car.images))
        .filter(Car.id == car_id)
        .first()
    )
    if not car:
        raise HTTPException(status_code=404, detail="Car not found.")

    if not payload.in_stock:
        car.stock = 0
    elif payload.stock is not None and payload.stock > 0:
        car.stock = payload.stock
    elif car.stock <= 0:
        car.stock = 1

    db.commit()
    db.refresh(car)
    return serialize_car(car)


@app.delete("/api/admin/cars/{car_id}")
def admin_delete_car(
    car_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found.")
    db.delete(car)
    db.commit()
    return {"message": "Car deleted successfully."}
