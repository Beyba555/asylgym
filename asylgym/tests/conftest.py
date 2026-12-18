"""Shared fixtures for unit and browser tests."""

from collections.abc import Iterator
from threading import Thread

import pytest
from playwright.sync_api import Page, sync_playwright

from asylgym.application import DEFAULT_HOST, create_application


@pytest.fixture(scope="session")
def site_url() -> Iterator[str]:
    """Start the website once for the browser test session."""
    server = create_application(port=0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://{DEFAULT_HOST}:{server.server_port}"
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


@pytest.fixture
def page() -> Iterator[Page]:
    """Provide an isolated Chromium page for each E2E test."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        browser_page = browser.new_page()
        try:
            yield browser_page
        finally:
            browser.close()
