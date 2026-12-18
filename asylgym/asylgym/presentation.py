"""Render the tariff catalog into the existing HTML page."""

from html import escape
from pathlib import Path

from asylgym.models import MembershipPlan, PriceCategory
from asylgym.service import PriceService

PRICE_PLACEHOLDERS: dict[str, str] = {
    "{{GYM_PRICE_ROWS}}": "gym",
    "{{ARMWRESTLING_PRICE_ROWS}}": "armwrestling",
}


def _format_tenge(amount: int) -> str:
    return f"{amount:,}".replace(",", " ")


def _render_plan(plan: MembershipPlan) -> str:
    note = f"<small>{escape(plan.note)}</small>" if plan.note else ""
    times = "".join(f"<span>{escape(option.hours)}</span>" for option in plan.options)
    prices = "".join(
        f"<span>{_format_tenge(option.amount_tenge)} ₸</span>" for option in plan.options
    )
    benefits = escape(plan.benefits or "—")
    return (
        '<div class="price-row">'
        f'<div class="price-name">{escape(plan.name)}{note}</div>'
        f'<div class="price-time">{times}</div>'
        f'<div class="price-cost">{prices}</div>'
        f'<div class="price-bonus">{benefits}</div>'
        "</div>"
    )


def _render_category(category: PriceCategory) -> str:
    return "\n".join(_render_plan(plan) for plan in category.plans)


def render_homepage(template_path: Path, price_service: PriceService) -> str:
    """Read the HTML template and fill its category placeholders."""
    page = template_path.read_text(encoding="utf-8")
    for placeholder, category_key in PRICE_PLACEHOLDERS.items():
        if placeholder not in page:
            raise ValueError(f"Missing tariff placeholder: {placeholder}")
        category = price_service.get_category(category_key)
        page = page.replace(placeholder, _render_category(category))
    return page
