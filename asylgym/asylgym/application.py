"""Application factory and dependency wiring."""

from http.server import HTTPServer
from pathlib import Path

from asylgym.repository import PriceRepository
from asylgym.server import create_server
from asylgym.service import PriceService

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
PROJECT_ROOT = Path(__file__).resolve().parent / "site"


def create_application(
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    project_root: Path = PROJECT_ROOT,
) -> HTTPServer:
    """Construct the repository, service, and HTTP server."""
    price_service = PriceService(PriceRepository())
    return create_server(price_service, project_root, host, port)
