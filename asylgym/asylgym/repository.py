"""In-memory storage for the club's published tariff catalog."""

from dataclasses import dataclass

from asylgym.models import MembershipPlan, PriceCategory, PriceOption


def _option(hours: str, amount_tenge: int) -> PriceOption:
    return PriceOption(hours=hours, amount_tenge=amount_tenge)


def _normalize_key(key: str) -> str:
    return key.strip().casefold()


DEFAULT_CATEGORIES: tuple[PriceCategory, ...] = (
    PriceCategory(
        key="gym",
        title="Тренажёрный зал",
        plans=(
            MembershipPlan(
                key="8-visits",
                name="8 посещений",
                options=(_option("07:00–17:00", 12_000), _option("07:00–22:30", 15_000)),
            ),
            MembershipPlan(
                key="12-visits",
                name="12 посещений",
                options=(_option("07:00–17:00", 15_000), _option("07:00–22:30", 20_000)),
            ),
            MembershipPlan(
                key="12-visits-concession",
                name="12 посещений",
                options=(_option("07:00–17:00", 10_000), _option("17:00–22:30", 15_000)),
                note=("Школьникам, студентам, пенсионерам и людям с ограниченными возможностями"),
                benefits="Льготный тариф",
            ),
            MembershipPlan(
                key="student-unlimited",
                name="Безлимит для школьников и студентов",
                options=(_option("Весь день", 20_000),),
                benefits="Без ограничений",
            ),
            MembershipPlan(
                key="unlimited",
                name="Безлимит",
                options=(_option("Весь день", 25_000),),
                benefits="+1 гость · 3 заморозки",
            ),
            MembershipPlan(
                key="3-month-unlimited",
                name="3 месяца безлимит",
                options=(_option("07:00–17:00", 36_000), _option("07:00–22:30", 45_000)),
                benefits="До 3 гостей · 10 заморозок",
            ),
            MembershipPlan(
                key="6-month-unlimited",
                name="6 месяцев безлимит",
                options=(_option("07:00–17:00", 65_000), _option("07:00–22:30", 85_000)),
                benefits="До 6 гостей · 20 заморозок",
            ),
            MembershipPlan(
                key="12-month-unlimited",
                name="12 месяцев безлимит",
                options=(_option("07:00–17:00", 110_000), _option("07:00–22:30", 140_000)),
                benefits="До 12 гостей · 30 заморозок",
            ),
            MembershipPlan(
                key="single-visit",
                name="Разовое посещение",
                options=(_option("Весь день", 5_000),),
                benefits="Приходи на тренировку",
            ),
        ),
    ),
    PriceCategory(
        key="armwrestling",
        title="Армрестлинг",
        plans=(
            MembershipPlan(
                key="12-visits-concession",
                name="12 посещений",
                options=(_option("07:00–17:00", 10_000), _option("07:00–22:30", 15_000)),
                note=("Школьникам, студентам, пенсионерам и людям с ограниченными возможностями"),
                benefits="Льготный тариф",
            ),
            MembershipPlan(
                key="adult-unlimited",
                name="Взрослый безлимит",
                options=(_option("Весь день", 30_000),),
                benefits="Без ограничений",
            ),
            MembershipPlan(
                key="student-unlimited",
                name="Безлимит для школьников и студентов",
                options=(_option("Весь день", 20_000),),
                benefits="Специальный тариф",
            ),
            MembershipPlan(
                key="3-month-unlimited",
                name="3 месяца безлимит",
                options=(_option("Весь день", 60_000),),
                benefits="Тренируйся регулярно",
            ),
            MembershipPlan(
                key="single-visit",
                name="Разовое посещение",
                options=(_option("Весь день", 5_000),),
                benefits="Приходи на тренировку",
            ),
        ),
    ),
)


def _validate_unique_category_keys(categories: tuple[PriceCategory, ...]) -> None:
    keys = tuple(_normalize_key(category.key) for category in categories)
    if len(keys) != len(set(keys)):
        raise ValueError("Tariff category keys must be unique.")


def _validate_unique_plan_keys(categories: tuple[PriceCategory, ...]) -> None:
    for category in categories:
        keys = tuple(_normalize_key(plan.key) for plan in category.plans)
        if len(keys) != len(set(keys)):
            raise ValueError("Plan keys must be unique within a category.")


@dataclass(frozen=True, slots=True)
class PriceRepository:
    """Read-only repository backed by the supplied tariff catalog."""

    categories: tuple[PriceCategory, ...] = DEFAULT_CATEGORIES

    def __post_init__(self) -> None:
        _validate_unique_category_keys(self.categories)
        _validate_unique_plan_keys(self.categories)

    def list_categories(self) -> tuple[PriceCategory, ...]:
        """Return all categories in their display order."""
        return self.categories

    def get_category(self, key: str) -> PriceCategory | None:
        """Return a category by its key, or None when it is not stored."""
        normalized_key = _normalize_key(key)
        return next(
            (
                category
                for category in self.categories
                if _normalize_key(category.key) == normalized_key
            ),
            None,
        )
