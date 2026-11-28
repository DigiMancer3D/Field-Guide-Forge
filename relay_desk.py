#!/usr/bin/env python3
"""Run a dedicated source window for Field Guide Forge Relay Controller."""
import argparse
from concurrent.futures import Future, TimeoutError
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import secrets
import shutil
import signal
from socket import socketpair
import subprocess
from threading import Thread
from urllib.parse import urlsplit


ZOOM_LEVELS = (50, 67, 80, 90, 100, 110, 125, 150, 175, 200, 250, 300)
CLIENT_ID = re.compile(r"[a-f0-9-]{36}")


def web_url(value):
    if not isinstance(value, str) or len(value) > 3000 or re.search(r"[\s\x00-\x1f\\]", value):
        return None
    try:
        target = urlsplit(value)
        if target.scheme in ("http", "https") and target.hostname and target.username is None and target.password is None:
            return value
    except ValueError:
        pass
    return None


def make_controller(view, set_url):
    """Consume explicit commands on the window's GUI thread."""
    owner = None

    def command(message):
        nonlocal owner
        action = message.get("action")
        client = message.get("client")
        if not isinstance(client, str) or not CLIENT_ID.fullmatch(client):
            return {"ok": False, "error": "This relay request has no valid client."}
        if action == "connect":
            owner = client
        elif client != owner:
            return {"ok": False, "disconnected": True, "error": "This FGF tab is no longer paired. Connect again to take control."}

        def result(error=None, **data):
            reply = {"ok": error is None, "hasWindow": view.isVisible(), **data}
            if error:
                reply["error"] = error
            return reply

        if action in ("connect", "status"):
            return result()
        if action == "disconnect":
            owner = None
            return result()
        if action in ("open", "navigate"):
            target = web_url(message.get("url"))
            if not target:
                return result("Choose an HTTP or HTTPS source URL.")
            if action == "navigate" and not view.isVisible():
                return result("Open the source window first.")
            set_url(target)
            if action == "open":
                view.show()
            return result()
        if not view.isVisible():
            return result("The source window was closed. Open it again.")

        if action == "back":
            if not view.history().canGoBack():
                return result("This source window has no previous page.")
            view.back()
        elif action == "forward":
            if not view.history().canGoForward():
                return result("This source window has no next page.")
            view.forward()
        elif action == "reload":
            view.reload()
        elif action == "focus":
            view.showNormal()
            view.raise_()
            view.activateWindow()
        elif action in ("zoom-in", "zoom-out", "zoom-reset"):
            current = round(view.zoomFactor() * 100)
            if action == "zoom-in":
                zoom = next((level for level in ZOOM_LEVELS if level > current), current)
            elif action == "zoom-out":
                zoom = next((level for level in reversed(ZOOM_LEVELS) if level < current), current)
            else:
                zoom = 100
            view.setZoomFactor(zoom / 100)
            return result(zoom=round(view.zoomFactor() * 100))
        elif action == "scroll-up":
            view.page().runJavaScript("window.scrollBy(0,-Math.max(100,window.innerHeight*0.65))")
        elif action == "scroll-down":
            view.page().runJavaScript("window.scrollBy(0,Math.max(100,window.innerHeight*0.65))")
        elif action == "close":
            view.close()
        else:
            return result("Unknown relay command.")
        return result()

    return command


def start_server(path, submit, port=0):
    route = "/fgf-relay/" + secrets.token_urlsafe(32) + "/"

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(4)
            super().setup()

        def log_message(self, *_args):
            pass

        def local_origin(self):
            return f"http://127.0.0.1:{self.server.server_port}"

        def local_host(self):
            return self.headers.get("Host") == self.local_origin().split("://", 1)[1]

        def command_origin(self):
            origin = self.headers.get("Origin")
            return origin if origin in ("null", self.local_origin()) else None

        def cors(self, origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")

        def send_bytes(self, body, content_type, origin=None, head=False):
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            if origin:
                self.cors(origin)
            self.end_headers()
            if not head:
                self.wfile.write(body)

        def serve_document(self, head=False):
            if not self.local_host() or self.path != route:
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            try:
                content = path.read_bytes()
            except OSError:
                self.send_error(HTTPStatus.NOT_FOUND, "FGF HTML is unavailable")
                return
            self.send_bytes(content, "text/html; charset=utf-8", head=head)

        def do_GET(self):
            self.serve_document()

        def do_HEAD(self):
            self.serve_document(head=True)

        def do_OPTIONS(self):
            origin = self.command_origin()
            if not self.local_host() or self.path != route + "command" or not origin:
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            self.send_response(HTTPStatus.NO_CONTENT)
            self.cors(origin)
            self.send_header("Access-Control-Allow-Methods", "POST")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            if self.headers.get("Access-Control-Request-Private-Network") == "true":
                self.send_header("Access-Control-Allow-Private-Network", "true")
            self.end_headers()

        def do_POST(self):
            origin = self.command_origin()
            if not self.local_host() or self.path != route + "command" or not origin:
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            try:
                count = int(self.headers.get("Content-Length", "0"))
                if not 0 < count <= 8000 or self.headers.get_content_type() != "application/json":
                    raise ValueError
                message = json.loads(self.rfile.read(count))
                if not isinstance(message, dict) or not isinstance(message.get("action"), str):
                    raise ValueError
            except (ValueError, UnicodeError, OSError):
                self.send_error(HTTPStatus.BAD_REQUEST)
                return
            future = Future()
            submit((message, future))
            try:
                reply = future.result(timeout=3)
            except TimeoutError:
                future.cancel()
                reply = {"ok": False, "error": "The source window did not respond. Try again."}
            except Exception:
                reply = {"ok": False, "error": "The source window could not apply that command."}
            self.send_bytes(json.dumps(reply).encode("utf-8"), "application/json; charset=utf-8", origin)

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    return server, f"http://127.0.0.1:{server.server_port}{route}"


def open_browser(link):
    librewolf = shutil.which("librewolf")
    opener = shutil.which("xdg-open")
    commands = ([librewolf, link] if librewolf else None,
                [opener, link] if opener else None)
    for command in commands:
        if command:
            try:
                process = subprocess.Popen(command, cwd=Path.home())
                Thread(target=process.wait, daemon=True).start()
                return True
            except OSError:
                continue
    return False


def main():
    args = argparse.ArgumentParser(description=__doc__)
    default_html = Path.home() / "SBC_Streamer_Apps" / "FGF" / "index.html"
    args.add_argument("html", type=Path, nargs="?", default=default_html)
    args.add_argument("--port", type=int, default=0, help="loopback port (0 selects a free port)")
    args.add_argument("--open-browser", action="store_true", help="open FGF already connected")
    options = args.parse_args()
    path = options.html.expanduser().resolve()
    if path.suffix.lower() not in (".html", ".htm") or not path.is_file():
        args.error(f"Select an FGF HTML document: {path}")

    try:
        from PyQt6.QtCore import QObject, QSocketNotifier, QUrl, pyqtSignal
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtWebEngineWidgets import QWebEngineView
    except ImportError:
        args.exit(1, "Open FGF Companion Setup and choose Set up & open Relay Desk. "
                  "Manual CachyOS install: sudo pacman -S --needed python-pyqt6-webengine\n")

    app = QApplication(["FGF Relay Desk"])
    app.setQuitOnLastWindowClosed(False)
    view = QWebEngineView()
    view.setWindowTitle("FGF Relay Desk")
    view.resize(1100, 740)
    command = make_controller(view, lambda target: view.setUrl(QUrl(target)))

    def new_window(request):
        target = web_url(request.requestedUrl().toString())
        if request.isUserInitiated() and target:
            view.setUrl(QUrl(target))

    view.page().newWindowRequested.connect(new_window)

    class Dispatcher(QObject):
        requested = pyqtSignal(object)

        def handle(self, item):
            message, future = item
            if not future.set_running_or_notify_cancel():
                return
            try:
                future.set_result(command(message))
            except Exception as error:
                future.set_exception(error)

    dispatcher = Dispatcher()
    dispatcher.requested.connect(dispatcher.handle)
    server, link = start_server(path, dispatcher.requested.emit, options.port)
    if options.open_browser and open_browser(link):
        print("FGF Relay Desk is ready. The browser will open FGF already connected.", flush=True)
        print("If no FGF tab appears, open this link from your browser:", flush=True)
    else:
        print("FGF Relay Desk is ready. Open this link in your browser to connect automatically:", flush=True)
    print(link, flush=True)
    print("Keep this terminal open while presenting. Ctrl+C closes Relay Desk.", flush=True)
    wake_reader, wake_writer = socketpair()
    with wake_reader, wake_writer:
        wake_writer.setblocking(False)
        previous = signal.set_wakeup_fd(wake_writer.fileno())
        notifier = QSocketNotifier(wake_reader.fileno(), QSocketNotifier.Type.Read)

        def stop(_descriptor):
            wake_reader.recv(64)
            app.quit()

        notifier.activated.connect(stop)
        signal.signal(signal.SIGINT, lambda *_: None)
        signal.signal(signal.SIGTERM, lambda *_: None)
        try:
            return app.exec()
        finally:
            signal.set_wakeup_fd(previous)
            notifier.setEnabled(False)
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
