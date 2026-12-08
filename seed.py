from auth import hash_password
from database import SessionLocal
from models import Car, CarImage, User


SEED_CARS = [
    {
        "brand": "Rolls-Royce",
        "model": "Wraith Black Badge",
        "year": 2024,
        "price": 96600000.00,
        "fuel_type": "Petrol",
        "stock": 2,
        "description": (
            "Hand-built twin-turbocharged V12 grand tourer finished in bespoke "
            "Sapphire Blue with starlight headliner and hand-stitched full-grain leather."
        ),
        "images": [
            "https://images.unsplash.com/photo-1631295868223-63265b40d9e4?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1563720223185-11003d516935?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "brand": "Porsche",
        "model": "911 Carrera GTS",
        "year": 2025,
        "price": 46172000.00,
        "fuel_type": "Petrol",
        "stock": 3,
        "description": (
            "Precision-engineered rear-engine sports coupe delivering razor-sharp "
            "handling, Sport Chrono package, and track-ready carbon ceramic brakes."
        ),
        "images": [
            "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1614162692292-7ac56d7f7f1e?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "brand": "Mercedes-AMG",
        "model": "GT 63 Coupe",
        "year": 2025,
        "price": 50260000.00,
        "fuel_type": "Petrol",
        "stock": 4,
        "description": (
            "Handcrafted 4.0L V8 biturbo flagship coupe pairing sculpted aerodynamics "
            "with Nappa leather luxury and active rear-axle steering."
        ),
        "images": [
            "https://images.unsplash.com/photo-1618843479313-40f8afb4b4d8?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1605559424843-9e4c228bf1c2?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "brand": "BMW",
        "model": "M4 Competition",
        "year": 2024,
        "price": 24192000.00,
        "fuel_type": "Petrol",
        "stock": 5,
        "description": (
            "503-horsepower inline-six twin-turbo icon with M xDrive all-wheel drive, "
            "carbon fiber roof, and adaptive M suspension."
        ),
        "images": [
            "https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1617531653332-bd46c24f2068?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "brand": "Range Rover",
        "model": "Autobiography SUV",
        "year": 2025,
        "price": 39760000.00,
        "fuel_type": "Hybrid",
        "stock": 4,
        "description": (
            "Modern luxury SUV combining effortless plug-in hybrid refinement, "
            "executive rear seating, and all-terrain air suspension."
        ),
        "images": [
            "https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "brand": "Porsche",
        "model": "Taycan Turbo S",
        "year": 2025,
        "price": 54572000.00,
        "fuel_type": "Electric",
        "stock": 3,
        "description": (
            "All-electric performance sedan with 800-volt ultra-fast charging, "
            "dual-motor launch control, and whisper-quiet grand touring comfort."
        ),
        "images": [
            "https://images.unsplash.com/photo-1619767886558-efdc259cde1a?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1593941707882-a5bba14938c7?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "brand": "Ferrari",
        "model": "296 GTB",
        "year": 2024,
        "price": 90412000.00,
        "fuel_type": "Hybrid",
        "stock": 2,
        "description": (
            "Mid-rear plug-in hybrid berlinetta producing 819 combined horsepower "
            "with unmistakable Maranello aerodynamics and exhaust symphony."
        ),
        "images": [
            "https://images.unsplash.com/photo-1592198084033-aade902d1aae?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1583121274602-3e2820c69888?auto=format&fit=crop&w=1200&q=80",
        ],
    },
    {
        "brand": "Audi",
        "model": "RS e-tron GT",
        "year": 2025,
        "price": 41188000.00,
        "fuel_type": "Electric",
        "stock": 4,
        "description": (
            "Sculpted electric gran turismo featuring quattro torque vectoring, "
            "matrix LED laser headlights, and sustainable Dinamica cabin trim."
        ),
        "images": [
            "https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1542362567-b07e54358753?auto=format&fit=crop&w=1200&q=80",
        ],
    },
]


def seed() -> None:
    db = SessionLocal()
    try:
        users = [
            {
                "name": "Showroom Admin",
                "email": "admin@gmail.com",
                "password": "Admin@123",
                "role": "ADMIN",
            },
            {
                "name": "Demo Customer",
                "email": "user@gmail.com",
                "password": "User@123",
                "role": "USER",
            },
        ]

        for u in users:
            existing = db.query(User).filter(User.email == u["email"]).first()
            if not existing:
                db.add(
                    User(
                        name=u["name"],
                        email=u["email"],
                        password_hash=hash_password(u["password"]),
                        role=u["role"],
                    )
                )

        existing_cars = db.query(Car).count()
        if existing_cars == 0:
            for item in SEED_CARS:
                car = Car(
                    brand=item["brand"],
                    model=item["model"],
                    year=item["year"],
                    price=item["price"],
                    fuel_type=item["fuel_type"],
                    description=item["description"],
                    stock=item["stock"],
                )
                for url in item["images"]:
                    car.images.append(CarImage(image_url=url))
                db.add(car)

        db.commit()
        print("Database seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
