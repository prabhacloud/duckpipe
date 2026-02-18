"""Generate demo CSV data for the example e-commerce pipeline."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

PRODUCTS = ["Laptop", "Phone", "Tablet", "Headphones", "Keyboard", "Mouse", "Monitor", "Webcam"]
STATUSES = ["completed", "pending", "shipped", "cancelled"]
SEGMENTS = ["Enterprise", "SMB", "Startup", "Individual"]
FIRST_NAMES = ["Alice", "Bob", "Carol", "David", "Eve", "Frank", "Grace", "Hank", "Iris", "Jack"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]


def generate_data(output_dir: str = "data", n_customers: int = 50, n_orders: int = 200):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # -- Customers --
    customers = []
    for i in range(1, n_customers + 1):
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        email = f"{name.lower().replace(' ', '.')}+{i}@example.com"
        signup = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 700))
        customers.append({
            "customer_id": i,
            "name": name,
            "email": email,
            "segment": random.choice(SEGMENTS),
            "signup_date": signup.strftime("%Y-%m-%d %H:%M:%S"),
        })

    with open(out / "customers.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["customer_id", "name", "email", "segment", "signup_date"])
        writer.writeheader()
        writer.writerows(customers)

    # -- Orders --
    orders = []
    for i in range(1, n_orders + 1):
        cust = random.choice(customers)
        product = random.choice(PRODUCTS)
        amount = round(random.uniform(29.99, 2499.99), 2)
        status = random.choices(STATUSES, weights=[60, 15, 15, 10])[0]
        order_date = datetime(2024, 1, 1) + timedelta(
            days=random.randint(0, 400),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )
        orders.append({
            "order_id": i,
            "customer_id": cust["customer_id"],
            "product": product,
            "amount": amount,
            "status": status,
            "order_date": order_date.strftime("%Y-%m-%d %H:%M:%S"),
        })

    with open(out / "orders.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["order_id", "customer_id", "product", "amount", "status", "order_date"])
        writer.writeheader()
        writer.writerows(orders)

    print(f"✓ Generated {n_customers} customers → {out / 'customers.csv'}")
    print(f"✓ Generated {n_orders} orders     → {out / 'orders.csv'}")


if __name__ == "__main__":
    generate_data()
