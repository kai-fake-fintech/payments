"""The card gateway, and its sandbox for tests."""

from dataclasses import dataclass, field
from decimal import Decimal


class GatewayTimeout(Exception):
    """The gateway didn't answer in time; the charge may or may not be taken."""


class CardDeclined(Exception):
    """The card was declined."""


@dataclass(frozen=True)
class Charge:
    charge_id: str
    card_token: str
    amount: Decimal
    idempotency_key: str | None


@dataclass
class InMemoryGateway:
    declined_cards: set[str] = field(default_factory=set)
    slow: bool = False  # take the next charge, then time out like a busy gateway
    charges: list[Charge] = field(default_factory=list)

    def create_charge(
        self, card_token: str, amount: Decimal, idempotency_key: str | None = None
    ) -> Charge:
        if card_token in self.declined_cards:
            raise CardDeclined(card_token)
        if idempotency_key is not None:
            for charge in self.charges:
                if charge.idempotency_key == idempotency_key:
                    return charge
        charge = Charge(
            f"ch_{len(self.charges) + 1:04d}", card_token, amount, idempotency_key
        )
        self.charges.append(charge)
        if self.slow:
            self.slow = False
            raise GatewayTimeout(charge.charge_id)
        return charge
