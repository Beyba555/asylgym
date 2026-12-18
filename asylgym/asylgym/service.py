"""Business rules for looking up membership categories and plans."""

from collections.abc import Callable
from functools import partial

from asylgym.models import MembershipPlan, PriceCategory
from asylgym.repository import PriceRepository


class PriceCategoryNotFoundError(ValueError):
    """Raised when a requested tariff category does not exist."""


class MembershipPlanNotFoundError(ValueError):
    """Raised when a requested membership plan does not exist."""


class PriceService:
    """Normalize user input and dispatch category lookups to storage."""

    def __init__(self, repository: PriceRepository) -> None:
        self._category_strategies: dict[str, Callable[[], PriceCategory | None]] = {
            category.key.strip().casefold(): partial(repository.get_category, category.key)
            for category in repository.list_categories()
        }

    def list_categories(self) -> tuple[PriceCategory, ...]:
        """Return the available categories."""
        return tuple(
            category
            for strategy in self._category_strategies.values()
            if (category := strategy()) is not None
        )

    def get_category(self, category_key: str) -> PriceCategory:
        """Find a category using a case-insensitive key."""
        normalized_key = category_key.strip().casefold()
        strategy = self._category_strategies.get(normalized_key)
        if strategy is None:
            raise PriceCategoryNotFoundError(f"Unknown membership category: {category_key!r}")
        category = strategy()
        if category is None:
            raise PriceCategoryNotFoundError(
                f"Membership category is no longer available: {category_key!r}"
            )
        return category

    def get_plan(self, category_key: str, plan_key: str) -> MembershipPlan:
        """Find a plan by its unique key within a category."""
        category = self.get_category(category_key)
        normalized_key = plan_key.strip().casefold()
        if not normalized_key:
            raise MembershipPlanNotFoundError("Plan key cannot be empty.")

        for plan in category.plans:
            if plan.key.strip().casefold() == normalized_key:
                return plan

        raise MembershipPlanNotFoundError(f"Unknown plan {plan_key!r} in category {category_key!r}")
