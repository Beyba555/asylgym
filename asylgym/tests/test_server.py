"""HTTP boundary tests for the website server."""

from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from asylgym.application import create_application


def test_server_serves_assets_but_not_project_files(site_url: str) -> None:
    with urlopen(f"{site_url}/static/style.css") as response:
        assert response.status == 200
        assert response.headers["Content-Type"].startswith("text/css")

    with pytest.raises(HTTPError) as error:
        urlopen(f"{site_url}/pyproject.toml")

    assert error.value.code == 404

    with pytest.raises(HTTPError) as missing_route:
        urlopen(f"{site_url}/does-not-exist")

    assert missing_route.value.code == 404


def test_missing_homepage_template_returns_http_500(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<html>incomplete</html>", encoding="utf-8")
    server = create_application(port=0, project_root=tmp_path)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with pytest.raises(HTTPError) as error:
            urlopen(f"http://127.0.0.1:{server.server_port}/")
        assert error.value.code == 500
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def test_index_html_alias_serves_the_homepage(site_url: str) -> None:
    with urlopen(site_url) as homepage, urlopen(f"{site_url}/index.html") as alias:
        assert homepage.status == 200
        assert alias.status == 200
        assert alias.headers["Content-Type"].startswith("text/html")
        assert alias.read() == homepage.read()
