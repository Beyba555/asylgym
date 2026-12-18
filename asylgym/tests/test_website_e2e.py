"""End-to-end browser checks for desktop and mobile layouts."""

from playwright.sync_api import Page, expect


def test_desktop_homepage_shows_both_price_categories(page: Page, site_url: str) -> None:
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(site_url)

    expect(page.get_by_role("heading", name="ТРЕНАЖЁРНЫЙ ЗАЛ")).to_be_visible()
    expect(page.get_by_role("heading", name="АРМРЕСТЛИНГ")).to_be_visible()
    expect(page.get_by_text("12 000 ₸", exact=True)).to_be_visible()
    expect(page.get_by_text("30 000 ₸", exact=True)).to_be_visible()

    page.get_by_role("link", name="Армрестлинг").click()
    expect(page).to_have_url(f"{site_url}/#armwrestling")


def test_mobile_homepage_keeps_navigation_and_prices_visible(
    page: Page,
    site_url: str,
) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(site_url)

    navigation = page.get_by_role("navigation", name="Основная навигация")
    expect(navigation.get_by_role("link", name="Тренажёрный зал")).to_be_visible()
    expect(navigation.get_by_role("link", name="Армрестлинг")).to_be_visible()
    expect(page.get_by_role("link", name="Выбрать абонемент")).to_be_visible()
    expect(page.get_by_role("heading", name="ТРЕНАЖЁРНЫЙ ЗАЛ")).to_be_visible()
    expect(page.get_by_text("140 000 ₸", exact=True)).to_be_visible()

    page.get_by_role("link", name="Выбрать абонемент").click()
    expect(page).to_have_url(f"{site_url}/#prices")
