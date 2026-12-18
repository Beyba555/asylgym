import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


BASE_FOLDER = Path(__file__).resolve().parent
STATIC_FOLDER = BASE_FOLDER.parent / "static"
VISIT_HISTORY = []


def remember_visit(path, visits=[]):
    visits.append(path)
    print("Request: {}".format(path))
    return visits


class WebsiteHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global VISIT_HISTORY
        VISIT_HISTORY = remember_visit(self.path)

        try:
            if self.path == "/":
                file_path = BASE_FOLDER / "index.html"
                content_type = "text/html; charset=utf-8"
                opened_file = open(file_path, "rb")
                page_content = opened_file.read()
                opened_file.close()
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.end_headers()
                self.wfile.write(page_content)
            elif self.path == "/static/style.css":
                file_path = STATIC_FOLDER / "style.css"
                content_type = "text/css"
                opened_file = open(file_path, "rb")
                page_content = opened_file.read()
                opened_file.close()
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.end_headers()
                self.wfile.write(page_content)
            elif self.path == "/static/asylgym-logo.jpeg":
                file_path = STATIC_FOLDER / "asylgym-logo.jpeg"
                content_type = "image/jpeg"
                opened_file = open(file_path, "rb")
                page_content = opened_file.read()
                opened_file.close()
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.end_headers()
                self.wfile.write(page_content)
            else:
                self.send_response(404)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"Not found")
        except:
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Server error")


def start_server():
    server = HTTPServer(("127.0.0.1", 8001), WebsiteHandler)
    print("ASYL GYM website is running at http://{}:{}".format("127.0.0.1", 8001))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    server.server_close()


if __name__ == "__main__":
    start_server()
