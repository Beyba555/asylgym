"""Immutable domain models for gym membership pricing."""

from dataclasses import dataclass


def _require_text(value: object, field_name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be text.")
    return value


def _require_nonempty_text(value: object, field_name: str) -> None:
    text_value = _require_text(value, field_name)
    if not text_value.strip():
        raise ValueError(f"{field_name} cannot be empty.")


def _require_nonempty_tuple(value: object, message: str) -> None:
    if not isinstance(value, tuple):
        raise TypeError(message)
    if not value:
        raise ValueError(message)


def _require_instances(
    values: tuple[object, ...], expected_type: type[object], message: str
) -> None:
    if any(not isinstance(value, expected_type) for value in values):
        raise TypeError(message)


@dataclass(frozen=True, slots=True)
class PriceOption:
    """A membership price for a particular access schedule."""

    hours: str
    amount_tenge: int

    def __post_init__(self) -> None:
        _require_nonempty_text(self.hours, "Access hours")
        if isinstance(self.amount_tenge, bool) or not isinstance(self.amount_tenge, int):
            raise TypeError("Price must be an integer amount in tenge.")
        if self.amount_tenge <= 0:
            raise ValueError("Price must be greater than zero.")


@dataclass(frozen=True, slots=True)
class MembershipPlan:
    """One named membership plan and its price options."""

    key: str
    name: str
    options: tuple[PriceOption, ...]
    note: str = ""
    benefits: str = ""

    def __post_init__(self) -> None:
        _require_nonempty_text(self.key, "Plan key")
        _require_nonempty_text(self.name, "Plan name")
        _require_text(self.note, "Plan note")
        _require_text(self.benefits, "Plan benefits")
        _require_nonempty_tuple(self.options, "A plan must have at least one price option.")
        _require_instances(self.options, PriceOption, "Plan options must be PriceOption instances.")


@dataclass(frozen=True, slots=True)
class PriceCategory:
    """A collection of plans for one gym training area."""

    key: str
    title: str
    plans: tuple[MembershipPlan, ...]

    def __post_init__(self) -> None:
        _require_nonempty_text(self.key, "Category key")
        _require_nonempty_text(self.title, "Category title")
        _require_nonempty_tuple(self.plans, "A category must have at least one plan.")
        _require_instances(
            self.plans,
            MembershipPlan,
            "Category plans must be MembershipPlan instances.",
        )
