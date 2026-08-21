"""Entry point: a tiny CLI that wires auth, orders, and shipping together."""

from auth import login
from database import insert_order
from api_client import get_shipping_quote


def checkout(username: str, password: str, product_id: int, zip_code: str) -> None:
    token = login(username, password)
    if token is None:
        print("Login failed")
        return

    quote = get_shipping_quote(zip_code, weight_kg=1.2)
    insert_order(user_id=1, product_id=product_id, quantity=1)
    print(f"Order placed, shipping quote: {quote}")


if __name__ == "__main__":
    checkout("alice", "hunter2", product_id=42, zip_code="94107")
