"""Command-line entry point for the ASYL GYM website."""

from asylgym.application import DEFAULT_HOST, create_application


def main() -> None:
    """Run the web server until the user stops it."""
    with create_application() as server:
        print(f"ASYL GYM website is running at http://{DEFAULT_HOST}:{server.server_port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
