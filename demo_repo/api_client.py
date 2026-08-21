"""Wraps outbound HTTP calls to the payments and shipping APIs."""

import requests

PAYMENTS_BASE_URL = "https://api.payments.example.com/v1"
SHIPPING_BASE_URL = "https://api.shipping.example.com/v1"


def charge_card(amount_cents: int, card_token: str) -> dict:
    response = requests.post(
        f"{PAYMENTS_BASE_URL}/charges",
        json={"amount": amount_cents, "source": card_token},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def get_shipping_quote(zip_code: str, weight_kg: float) -> dict:
    response = requests.get(
        f"{SHIPPING_BASE_URL}/quote",
        params={"zip": zip_code, "weight": weight_kg},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()
