"""Charging a customer's card for an order."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from payments.gateway import Charge, GatewayTimeout


class Gateway(Protocol):
    def create_charge(
        self, card_token: str, amount: Decimal, idempotency_key: str | None = None
    ) -> Charge: ...


@dataclass(frozen=True)
class Order:
    order_ref: str
    card_token: str
    amount: Decimal


class ChargeService:
    def __init__(self, gateway: Gateway) -> None:
        self.gateway = gateway

    def charge(self, order: Order) -> Charge:
        if order.amount <= 0:
            raise ValueError("the amount must be positive")
        try:
            return self.gateway.create_charge(order.card_token, order.amount)
        except GatewayTimeout:
            # The gateway is sometimes slow at peak times: try once more.
            return self.gateway.create_charge(order.card_token, order.amount)
