"""Focused validation tests for tariff value objects."""

import pytest

from asylgym.models import MembershipPlan, PriceOption


@pytest.mark.parametrize("hours", ["", "   "])
def test_price_option_rejects_empty_access_hours(hours: str) -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        PriceOption(hours=hours, amount_tenge=1_000)


@pytest.mark.parametrize("amount", [True, 1.5])
def test_price_option_rejects_non_integer_amount(amount: int | float) -> None:
    with pytest.raises(TypeError, match="integer"):
        PriceOption(hours="Весь день", amount_tenge=amount)  # type: ignore[arg-type]


def test_membership_plan_rejects_non_price_options() -> None:
    with pytest.raises(TypeError, match="PriceOption instances"):
        MembershipPlan(
            key="standard",
            name="Стандарт",
            options=("not a price option",),  # type: ignore[arg-type]
        )
