from decimal import Decimal

import pytest

from payments.charge import ChargeService, Order
from payments.gateway import CardDeclined, InMemoryGateway


def test_a_good_card_is_charged_once() -> None:
    gateway = InMemoryGateway()
    charge = ChargeService(gateway).charge(Order("ORD-1", "tok_visa", Decimal("12.50")))
    assert charge.amount == Decimal("12.50")
    assert len(gateway.charges) == 1


def test_a_declined_card_is_not_charged() -> None:
    gateway = InMemoryGateway(declined_cards={"tok_bad"})
    with pytest.raises(CardDeclined):
        ChargeService(gateway).charge(Order("ORD-2", "tok_bad", Decimal("5.00")))
    assert gateway.charges == []


def test_a_zero_amount_is_refused() -> None:
    service = ChargeService(InMemoryGateway())
    with pytest.raises(ValueError):
        service.charge(Order("ORD-3", "tok_visa", Decimal("0")))
