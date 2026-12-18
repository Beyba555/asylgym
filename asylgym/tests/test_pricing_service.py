"""Unit tests for tariff models, repository, and service."""

import pytest

from asylgym.models import MembershipPlan, PriceCategory, PriceOption
from asylgym.repository import PriceRepository
from asylgym.service import (
    MembershipPlanNotFoundError,
    PriceCategoryNotFoundError,
    PriceService,
)


@pytest.fixture
def price_service() -> PriceService:
    return PriceService(PriceRepository())


def test_list_categories_returns_both_training_areas(price_service: PriceService) -> None:
    assert [category.key for category in price_service.list_categories()] == [
        "gym",
        "armwrestling",
    ]


def test_gym_category_has_nine_plans(price_service: PriceService) -> None:
    category = price_service.get_category("gym")

    assert category.title == "Тренажёрный зал"
    assert len(category.plans) == 9


def test_armwrestling_category_has_five_plans(price_service: PriceService) -> None:
    category = price_service.get_category("armwrestling")

    assert category.title == "Армрестлинг"
    assert len(category.plans) == 5


def test_category_lookup_ignores_case_and_surrounding_spaces(
    price_service: PriceService,
) -> None:
    category = price_service.get_category("  GYM  ")

    assert category.key == "gym"


def test_plan_lookup_returns_the_expected_prices(price_service: PriceService) -> None:
    plan = price_service.get_plan("gym", "8-visits")

    assert [option.amount_tenge for option in plan.options] == [12_000, 15_000]


def test_plan_lookup_is_case_insensitive(price_service: PriceService) -> None:
    plan = price_service.get_plan("armwrestling", "ADULT-UNLIMITED")

    assert plan.options[0].amount_tenge == 30_000


def test_unknown_category_is_rejected(price_service: PriceService) -> None:
    with pytest.raises(PriceCategoryNotFoundError):
        price_service.get_category("swimming")


def test_empty_plan_key_is_rejected(price_service: PriceService) -> None:
    with pytest.raises(MembershipPlanNotFoundError):
        price_service.get_plan("gym", " ")


def test_zero_price_is_rejected() -> None:
    with pytest.raises(ValueError, match="greater than zero"):
        PriceOption(hours="Весь день", amount_tenge=0)


def test_plan_without_price_options_is_rejected() -> None:
    with pytest.raises(ValueError, match="at least one"):
        MembershipPlan(key="unlimited", name="Безлимит", options=())


def test_duplicate_plan_keys_are_rejected() -> None:
    plan = MembershipPlan(
        key="same-plan",
        name="Безлимит",
        options=(PriceOption(hours="Весь день", amount_tenge=25_000),),
    )

    with pytest.raises(ValueError, match="must be unique"):
        category = PriceCategory(key="gym", title="Тренажёрный зал", plans=(plan, plan))
        PriceRepository(categories=(category,))


def test_casefold_duplicate_category_keys_are_rejected() -> None:
    category = PriceCategory(
        key="GYM",
        title="Зал",
        plans=(
            MembershipPlan(key="standard", name="Стандарт", options=(PriceOption("Весь день", 1),)),
        ),
    )
    duplicate = PriceCategory(
        key="gym",
        title="Другой зал",
        plans=(
            MembershipPlan(key="standard", name="Стандарт", options=(PriceOption("Весь день", 1),)),
        ),
    )

    with pytest.raises(ValueError, match="category keys must be unique"):
        PriceRepository(categories=(category, duplicate))


def test_casefold_duplicate_plan_keys_are_rejected() -> None:
    first = MembershipPlan(key="Plan-A", name="Первый", options=(PriceOption("Весь день", 1),))
    second = MembershipPlan(key="plan-a", name="Второй", options=(PriceOption("Весь день", 2),))
    category = PriceCategory(key="gym", title="Зал", plans=(first, second))

    with pytest.raises(ValueError, match="Plan keys must be unique"):
        PriceRepository(categories=(category,))


def test_repository_and_service_normalize_custom_keys() -> None:
    plan = MembershipPlan(key="Plan-A", name="План", options=(PriceOption("Весь день", 1),))
    repository = PriceRepository(categories=(PriceCategory(key="GYM", title="Зал", plans=(plan,)),))
    service = PriceService(repository)

    assert service.get_category(" gym ").key == "GYM"
    assert service.get_plan("GYM", " plan-a ") == plan


@pytest.mark.parametrize("amount", [True, 1.5])
def test_non_integer_price_is_rejected(amount: int | float) -> None:
    with pytest.raises(TypeError, match="integer"):
        PriceOption(hours="Весь день", amount_tenge=amount)  # type: ignore[arg-type]


def test_unknown_plan_key_is_rejected(price_service: PriceService) -> None:
    with pytest.raises(MembershipPlanNotFoundError, match="Unknown plan"):
        price_service.get_plan("gym", "water-polo")


@pytest.mark.parametrize("note, benefits", [(None, ""), ("", None)])
def test_plan_optional_text_fields_reject_non_text_values(
    note: str | None,
    benefits: str | None,
) -> None:
    with pytest.raises(TypeError, match="must be text"):
        MembershipPlan(
            key="standard",
            name="Стандарт",
            options=(PriceOption(hours="Весь день", amount_tenge=1_000),),
            note=note,  # type: ignore[arg-type]
            benefits=benefits,  # type: ignore[arg-type]
        )
