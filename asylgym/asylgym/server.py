"""HTTP server and request routing for the ASYL GYM website."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from asylgym.presentation import render_homepage
from asylgym.service import PriceService


@dataclass(frozen=True, slots=True)
class HttpResponse:
    """A small HTTP response used by route handlers."""

    status_code: int
    content_type: str
    body: bytes


class WebsiteRequestHandler(BaseHTTPRequestHandler):
    """Render the home page and serve the explicitly allowed assets."""

    def __init__(
        self,
        *args: Any,
        price_service: PriceService,
        project_root: Path,
        **kwargs: Any,
    ) -> None:
        self._price_service = price_service
        self._project_root = project_root
        self._routes = self._build_routes()
        super().__init__(*args, **kwargs)

    def _build_routes(self) -> dict[str, Callable[[], HttpResponse]]:
        """Create the route table separately from request-handler setup."""
        return {
            "/": self._homepage_response,
            "/index.html": self._homepage_response,
            "/static/style.css": partial(
                self._static_response,
                self._project_root / "static" / "style.css",
                "text/css",
            ),
            "/static/asylgym-logo.jpeg": partial(
                self._static_response,
                self._project_root / "static" / "asylgym-logo.jpeg",
                "image/jpeg",
            ),
        }

    def do_GET(self) -> None:  # pylint: disable=invalid-name
        """Dispatch the request to a page or an approved static file."""
        route = self._routes.get(urlsplit(self.path).path)
        if route is None:
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        try:
            response = route()
        except (OSError, ValueError):
            self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR)
            return
        self.send_response(response.status_code)
        self.send_header("Content-Type", response.content_type)
        self.send_header("Content-Length", str(len(response.body)))
        self.end_headers()
        self.wfile.write(response.body)

    def _homepage_response(self) -> HttpResponse:
        page = render_homepage(self._project_root / "index.html", self._price_service)
        return HttpResponse(
            status_code=HTTPStatus.OK,
            content_type="text/html; charset=utf-8",
            body=page.encode("utf-8"),
        )

    @staticmethod
    def _static_response(file_path: Path, content_type: str) -> HttpResponse:
        return HttpResponse(
            status_code=HTTPStatus.OK,
            content_type=content_type,
            body=file_path.read_bytes(),
        )


def create_server(
    price_service: PriceService,
    project_root: Path,
    host: str,
    port: int,
) -> HTTPServer:
    """Build a server with injected pricing and project dependencies."""
    handler = partial(
        WebsiteRequestHandler,
        price_service=price_service,
        project_root=project_root,
    )
    return HTTPServer((host, port), handler)
