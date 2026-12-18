"""HTML presentation tests for the tariff catalog."""

from pathlib import Path

import pytest

from asylgym.models import MembershipPlan, PriceCategory, PriceOption
from asylgym.presentation import render_homepage
from asylgym.repository import PriceRepository
from asylgym.service import PriceService


def test_render_homepage_escapes_catalog_values(tmp_path: Path) -> None:
    gym_plan = MembershipPlan(
        key="standard",
        name='<img src=x onerror="alert(1)">',
        options=(PriceOption(hours="Весь день", amount_tenge=1_000),),
        note="<script>bad()</script>",
        benefits="<b>free</b>",
    )
    categories = (
        PriceCategory(key="gym", title="Зал", plans=(gym_plan,)),
        PriceCategory(
            key="armwrestling",
            title="Армрестлинг",
            plans=(MembershipPlan("basic", "Базовый", (PriceOption("Весь день", 2_000),)),),
        ),
    )
    template = tmp_path / "index.html"
    template.write_text("{{GYM_PRICE_ROWS}} {{ARMWRESTLING_PRICE_ROWS}}", encoding="utf-8")

    result = render_homepage(template, PriceService(PriceRepository(categories)))

    assert "&lt;img" in result
    assert "&lt;script&gt;bad()&lt;/script&gt;" in result
    assert "&lt;b&gt;free&lt;/b&gt;" in result
    assert "<img src=x" not in result


def test_render_homepage_rejects_missing_placeholder(tmp_path: Path) -> None:
    template = tmp_path / "index.html"
    template.write_text("No tariff placeholders", encoding="utf-8")

    with pytest.raises(ValueError, match="Missing tariff placeholder"):
        render_homepage(template, PriceService(PriceRepository()))


def test_render_homepage_formats_prices_and_fills_empty_benefits(tmp_path: Path) -> None:
    plan = MembershipPlan(
        key="standard",
        name="Стандарт",
        options=(PriceOption(hours="Весь день", amount_tenge=1_234),),
    )
    categories = (
        PriceCategory(key="gym", title="Зал", plans=(plan,)),
        PriceCategory(
            key="armwrestling",
            title="Армрестлинг",
            plans=(MembershipPlan("basic", "Базовый", (PriceOption("Весь день", 2_000),)),),
        ),
    )
    template = tmp_path / "index.html"
    template.write_text("{{GYM_PRICE_ROWS}} {{ARMWRESTLING_PRICE_ROWS}}", encoding="utf-8")

    result = render_homepage(template, PriceService(PriceRepository(categories)))

    assert "1 234 ₸" in result
    assert ">—</div>" in result
    assert "{{GYM_PRICE_ROWS}}" not in result
    assert "{{ARMWRESTLING_PRICE_ROWS}}" not in result
