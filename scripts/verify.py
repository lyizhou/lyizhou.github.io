#!/usr/bin/env python3
"""Quality gates and verification screenshots for the 2ThetaLab homepage."""

from __future__ import annotations

import argparse
import base64
import html.parser
import http.server
import json
import os
import re
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERIFY_DIR = ROOT / ".verify"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

REQUIRED_FILES = [
    "index.html",
    "styles.css",
    "app.js",
    "favicon.svg",
    "og-card.png",
    "robots.txt",
    "sitemap.xml",
    "studio/index.html",
    "studio/styles.css",
    "studio/app.js",
    "studio/assets/noir-presso-15s.mp4",
    "studio/assets/noir-presso-poster.jpg",
    "studio/assets/shot1.jpg",
    "studio/assets/shot2.jpg",
]

FORBIDDEN_HOSTS = [
    "fonts.googleapis.com",
    "unpkg.com",
    "cdn.jsdelivr.net",
]

VERIFIED_URLS = {
    "https://x.com/2thetalab",
    "https://x.com/2thetalab/status/2129796093793964083",
    "https://x.com/2thetalab/status/2129629400434171941",
    "https://apify.com/lyizhou/apify-academic-pdf-markdown",
    "https://apify.com/lyizhou/shopify-store-intelligence",
    "https://apify.com/lyizhou/apify-bilibili-scraper",
    "https://rapidapi.com/yiouliu2333/api/bilibili-scraper-api1",
    "https://lyizhou.github.io/shoppulse/",
    "https://lyizhou.github.io/buywise/",
    "https://blog.opentrading.tech",
    "https://github.com/lyizhou",
    "https://github.com/lyizhou/blog",
    "https://github.com/lyizhou/shoppulse",
    "https://github.com/lyizhou/buywise",
    "https://github.com/lyizhou/rules",
    "https://github.com/lyizhou/openusage",
    "https://apify.com/lyizhou",
}

REQUIRED_LINKS = set(VERIFIED_URLS)


class LinkCollector(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        values = dict(attrs)
        if values.get("href"):
            self.links.append(
                {
                    "href": values.get("href"),
                    "target": values.get("target"),
                    "rel": values.get("rel"),
                }
            )


class Checks:
    def __init__(self) -> None:
        self.total = 0
        self.failed = 0

    def check(self, condition: bool, message: str, detail: str = "") -> None:
        self.total += 1
        if condition:
            print(f"  [OK]   {message}")
            return
        self.failed += 1
        print(f"  [FAIL] {message}")
        if detail:
            print(f"         {detail}")

    def section(self, title: str) -> None:
        print(f"\n{title}")


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def extract_object(src: str, name: str) -> str:
    match = re.search(r"\n\s+" + re.escape(name) + r":\s*\{", src)
    if not match:
        raise ValueError(f"dictionary '{name}' not found in app.js")
    start = src.index("{", match.start())
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(src)):
        char = src[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return src[start : index + 1]
    raise ValueError(f"unterminated dictionary '{name}'")


def dict_keys(block: str) -> set[str]:
    return set(re.findall(r'"([A-Za-z0-9_.\-]+)"\s*:', block))


def local_target(ref: str, base: Path) -> Path | None:
    clean = ref.split("#", 1)[0].split("?", 1)[0].strip()
    if not clean:
        return None
    target = (ROOT / clean.lstrip("/")) if clean.startswith("/") else (base / clean)
    if target.is_dir():
        target = target / "index.html"
    return target


def local_refs(html: str) -> list[str]:
    return [
        ref
        for ref in re.findall(r'(?:href|src)="([^"]+)"', html)
        if not ref.startswith(("#", "http://", "https://", "mailto:", "data:", "tel:"))
    ]


def check_static(checks: Checks) -> None:
    checks.section("Assets")
    for name in REQUIRED_FILES:
        path = ROOT / name
        checks.check(path.is_file() and path.stat().st_size > 0, f"{name} exists")

    og_path = ROOT / "og-card.png"
    if og_path.is_file():
        try:
            width, height = png_size(og_path)
            checks.check((width, height) == (1200, 630), f"og-card.png is 1200x630 (found {width}x{height})")
        except ValueError as error:
            checks.check(False, "og-card.png is a valid PNG", str(error))

    index_html = (ROOT / "index.html").read_text(encoding="utf-8")
    studio_html = (ROOT / "studio/index.html").read_text(encoding="utf-8")
    for page, html, base in (
        ("index.html", index_html, ROOT),
        ("studio/index.html", studio_html, ROOT / "studio"),
    ):
        missing_refs = []
        for ref in local_refs(html):
            target = local_target(ref, base)
            if not target or not target.is_file():
                missing_refs.append(ref)
        checks.check(not missing_refs, f"all local href/src references resolve in {page}", ", ".join(missing_refs))

    checks.section("External dependencies")
    runtime = "\n".join(
        (ROOT / name).read_text(encoding="utf-8")
        for name in ("index.html", "styles.css", "app.js", "studio/index.html", "studio/styles.css", "studio/app.js")
    )
    found_hosts = [host for host in FORBIDDEN_HOSTS if host in runtime]
    checks.check(not found_hosts, "zero forbidden CDN scripts/fonts", ", ".join(found_hosts))
    script_sources = re.findall(r'<script[^>]+src="([^"]+)"', index_html + studio_html)
    checks.check(
        all(not source.startswith(("http://", "https://", "//")) for source in script_sources),
        "all scripts are local",
        ", ".join(script_sources),
    )

    checks.section("Bilingual dictionary")
    html_keys = set(re.findall(r'data-i18n="([^"]+)"', index_html))
    app_source = (ROOT / "app.js").read_text(encoding="utf-8")
    en_keys = dict_keys(extract_object(app_source, "en"))
    zh_keys = dict_keys(extract_object(app_source, "zh"))

    checks.check(bool(html_keys), f"index.html declares {len(html_keys)} data-i18n keys")
    missing_en = sorted(html_keys - en_keys)
    missing_zh = sorted(html_keys - zh_keys)
    checks.check(not missing_en, "every data-i18n key exists in en", ", ".join(missing_en))
    checks.check(not missing_zh, "every data-i18n key exists in zh", ", ".join(missing_zh))
    checks.check(en_keys == zh_keys, f"en/zh key parity ({len(en_keys)} keys)")
    checks.check(
        {"meta.title", "meta.description", "contact.copied"}.issubset(en_keys),
        "runtime-only keys (title, description, copied) are present",
    )

    studio_keys = set(re.findall(r'data-i18n="([^"]+)"', studio_html))
    studio_aria_keys = set(re.findall(r'data-i18n-aria="([^"]+)"', studio_html))
    studio_source = (ROOT / "studio/app.js").read_text(encoding="utf-8")
    studio_en = dict_keys(extract_object(studio_source, "en"))
    studio_zh = dict_keys(extract_object(studio_source, "zh"))

    checks.check(bool(studio_keys), f"studio/index.html declares {len(studio_keys)} data-i18n keys")
    checks.check(
        not sorted(studio_keys - studio_en),
        "every studio data-i18n key exists in en",
        ", ".join(sorted(studio_keys - studio_en)),
    )
    checks.check(
        not sorted(studio_keys - studio_zh),
        "every studio data-i18n key exists in zh",
        ", ".join(sorted(studio_keys - studio_zh)),
    )
    checks.check(
        studio_aria_keys.issubset(studio_en) and studio_aria_keys.issubset(studio_zh),
        "every studio data-i18n-aria key exists in en/zh",
        ", ".join(sorted(studio_aria_keys - studio_en - studio_zh)),
    )
    checks.check(studio_en == studio_zh, f"studio en/zh key parity ({len(studio_en)} keys)")

    checks.section("Links")
    collector = LinkCollector()
    collector.feed(index_html)
    collector.feed(studio_html)
    external = [link for link in collector.links if not str(link["href"]).startswith("#")]
    bad_schemes = []
    bad_urls = []
    bad_rel = []
    bad_local = []
    for link in external:
        href = str(link["href"]).strip()
        if href.startswith("mailto:"):
            continue
        if not href.startswith(("https://", "http://", "//")):
            base = ROOT / "studio" if href.startswith(("assets/", "../")) else ROOT
            target = local_target(href, base)
            if not target or not target.is_file():
                bad_local.append(href)
            continue
        if not href.startswith("https://"):
            bad_schemes.append(href)
            continue
        if href.rstrip("/") not in {url.rstrip("/") for url in VERIFIED_URLS}:
            bad_urls.append(href)
        if link["target"] == "_blank":
            rel = set((link["rel"] or "").split())
            if not {"noopener", "noreferrer"}.issubset(rel):
                bad_rel.append(href)

    checks.check(not bad_schemes, "all external links use https:// or mailto:", ", ".join(bad_schemes))
    checks.check(not bad_urls, "all external links match the verified URL list", ", ".join(bad_urls))
    checks.check(not bad_local, "all in-site links resolve to files", ", ".join(bad_local))
    checks.check(not bad_rel, "all target=_blank links use rel=noopener noreferrer", ", ".join(bad_rel))

    present = {str(link["href"]).rstrip("/") for link in external}
    missing_links = sorted(url.rstrip("/") for url in REQUIRED_LINKS if url.rstrip("/") not in present)
    checks.check(not missing_links, "every required destination is linked", ", ".join(missing_links))
    checks.check(
        'data-copy-email="yiouliu2333@gmail.com"' in index_html and "mailto:" in app_source,
        "copy button and mailto fallback target yiouliu2333@gmail.com",
    )
    checks.check('href="/studio/"' in index_html, "homepage links to /studio/")

    checks.section("Metadata")
    checks.check(
        (ROOT / "robots.txt").read_text(encoding="utf-8").find("https://lyizhou.github.io/sitemap.xml") != -1,
        "robots.txt points to the sitemap",
    )
    checks.check(
        (ROOT / "sitemap.xml").read_text(encoding="utf-8").find("https://lyizhou.github.io/") != -1,
        "sitemap.xml points to the canonical site",
    )
    checks.check(
        (ROOT / "sitemap.xml").read_text(encoding="utf-8").find("https://lyizhou.github.io/studio/") != -1,
        "sitemap.xml lists /studio/",
    )
    checks.check(
        'property="og:image" content="https://lyizhou.github.io/og-card.png"' in index_html,
        "og:image points to the social card",
    )
    checks.check(
        'name="twitter:card" content="summary_large_image"' in index_html,
        "twitter:card is summary_large_image",
    )

    checks.section("Studio page")
    video_tag = re.search(r"<video[^>]*>", studio_html, re.S)
    video_markup = video_tag.group(0) if video_tag else ""
    checks.check(
        all(token in video_markup for token in ("controls", "playsinline", 'preload="metadata"', 'poster="assets/noir-presso-poster.jpg"')),
        "showreel uses native HTML5 video with poster + metadata preload",
    )
    checks.check(
        '<source src="assets/noir-presso-15s.mp4" type="video/mp4">' in studio_html,
        "showreel source points to the local 15s MP4",
    )
    checks.check(
        "mailto:onezhouliu@gmail.com?subject=2ThetaLab%20Studio%20Video%20Brief" in studio_html,
        "primary CTA uses the pre-filled 2ThetaLab Studio brief mailto",
    )
    checks.check(
        'href="https://x.com/2thetalab"' in studio_html and 'rel="noopener noreferrer"' in studio_html,
        "X DM CTA points to @2thetalab with safe rel",
    )
    checks.check(
        all(name in studio_html for name in ("15s Product Ad", "30s Brand / Launch Film", "DTC Monthly 4-Pack")),
        "all three package names are present",
    )
    checks.check(
        all(price in studio_html for price in ('$149', '$299', '$499')),
        "all three USD prices are present",
    )
    checks.check(
        all(shot in studio_html for shot in ("85MM MACRO", "ALPINE LIFESTYLE", "HERO VECTOR END-CARD")),
        "all three real shot breakdowns are present",
    )
    checks.check(
        "powered by Creem" in studio_html and "Invoice available" in studio_html,
        "footer states Creem checkout status and invoice availability",
    )


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def http_json(port: int, path: str, method: str = "GET") -> dict:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method)
    with opener.open(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


class DevToolsSocket:
    """Minimal RFC 6455 client for the Chrome DevTools Protocol."""

    def __init__(self, url: str) -> None:
        parsed = urllib.parse.urlparse(url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        self.socket = socket.create_connection((host, port), timeout=20)
        self.socket.settimeout(20)
        self.buffer = b""
        self.next_id = 0
        self.events: list[dict] = []

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        path = parsed.path + (("?" + parsed.query) if parsed.query else "")
        handshake = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.socket.sendall(handshake.encode("ascii"))

        response = b""
        while b"\r\n\r\n" not in response:
            chunk = self.socket.recv(4096)
            if not chunk:
                raise ConnectionError("DevTools closed during handshake")
            response += chunk
        head, _, rest = response.partition(b"\r\n\r\n")
        if b" 101 " not in head.split(b"\r\n")[0]:
            raise ConnectionError(f"DevTools handshake failed: {head[:120]!r}")
        self.buffer = rest

    def _read_exact(self, size: int) -> bytes:
        data = self.buffer[:size]
        self.buffer = self.buffer[size:]
        while len(data) < size:
            chunk = self.socket.recv(size - len(data))
            if not chunk:
                raise ConnectionError("DevTools socket closed")
            data += chunk
        return data

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        length = len(payload)
        header = bytearray([0x80 | opcode])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack(">H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack(">Q", length))
        mask = os.urandom(4)
        header.extend(mask)
        masked = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
        self.socket.sendall(bytes(header) + masked)

    def _recv_frame(self) -> tuple[bool, int, bytes]:
        first, second = self._read_exact(2)
        final = bool(first & 0x80)
        opcode = first & 0x0F
        masked = bool(second & 0x80)
        length = second & 0x7F
        if length == 126:
            length = struct.unpack(">H", self._read_exact(2))[0]
        elif length == 127:
            length = struct.unpack(">Q", self._read_exact(8))[0]
        mask = self._read_exact(4) if masked else b""
        data = self._read_exact(length)
        if masked:
            data = bytes(byte ^ mask[index % 4] for index, byte in enumerate(data))
        return final, opcode, data

    def _recv_message(self) -> bytes:
        fragments: list[bytes] = []
        while True:
            final, opcode, data = self._recv_frame()
            if opcode == 0x9:
                self._send_frame(0xA, data)
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:
                raise ConnectionError("DevTools closed the page socket")
            if opcode in (0x0, 0x1, 0x2):
                fragments.append(data)
            if final:
                return b"".join(fragments)

    def command(self, method: str, params: dict | None = None) -> dict:
        self.next_id += 1
        ident = self.next_id
        payload = json.dumps({"id": ident, "method": method, "params": params or {}})
        self._send_frame(0x1, payload.encode("utf-8"))
        while True:
            message = json.loads(self._recv_message().decode("utf-8"))
            if message.get("id") != ident:
                if "method" in message:
                    self.events.append(message)
                continue
            if "error" in message:
                raise RuntimeError(f"{method}: {message['error']}")
            return message.get("result", {})

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except OSError:
            pass
        self.socket.close()


class ChromePage:
    def __init__(self, profile: Path) -> None:
        self.port = free_port()
        self.profile = profile
        self.process = subprocess.Popen(
            [
                str(CHROME),
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-background-networking",
                "--force-device-scale-factor=1",
                f"--user-data-dir={profile}",
                f"--remote-debugging-port={self.port}",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        deadline = time.time() + 12
        while time.time() < deadline:
            try:
                http_json(self.port, "/json/version")
                break
            except (OSError, ValueError):
                time.sleep(0.1)
        else:
            self.process.terminate()
            raise RuntimeError("Chrome DevTools did not start")

        target = http_json(self.port, "/json/new?about:blank", method="PUT")
        self.ws = DevToolsSocket(target["webSocketDebuggerUrl"])
        self.ws.command("Page.enable")
        self.ws.command("Runtime.enable")
        self.ws.command("Log.enable")

    def set_viewport(self, width: int, height: int, mobile: bool) -> None:
        self.ws.command(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": mobile,
                "screenWidth": width,
                "screenHeight": height,
            },
        )

    def evaluate(self, expression: str) -> object:
        result = self.ws.command(
            "Runtime.evaluate",
            {"expression": expression, "returnByValue": True, "awaitPromise": False},
        )
        return result.get("result", {}).get("value")

    def navigate(self, url: str) -> None:
        self.ws.events.clear()
        self.ws.command("Page.navigate", {"url": url})
        deadline = time.time() + 8
        while time.time() < deadline:
            if self.evaluate("document.readyState") == "complete":
                break
            time.sleep(0.1)
        time.sleep(0.25)

    def console_errors(self) -> list[str]:
        errors: list[str] = []
        for event in self.ws.events:
            method = event.get("method")
            params = event.get("params", {})
            if method == "Runtime.exceptionThrown":
                details = params.get("exceptionDetails", {})
                exception = details.get("exception", {})
                errors.append(str(exception.get("description") or details.get("text") or "uncaught exception"))
            elif method == "Log.entryAdded":
                entry = params.get("entry", {})
                if entry.get("level") == "error":
                    errors.append(str(entry.get("text") or entry.get("url") or "console error"))
        return errors

    def screenshot(self, output: Path) -> None:
        result = self.ws.command(
            "Page.captureScreenshot",
            {"format": "png", "fromSurface": True, "captureBeyondViewport": False},
        )
        output.write_bytes(base64.b64decode(result["data"]))

    def close(self) -> None:
        try:
            self.ws.close()
        finally:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()


def check_runtime(checks: Checks, page: ChromePage, base_url: str) -> None:
    checks.section("Runtime language")
    page.set_viewport(1440, 900, False)
    page.navigate(base_url + "index.html?lang=zh")
    raw = page.evaluate(
        "JSON.stringify({lang: document.documentElement.lang,"
        " state: document.documentElement.getAttribute('data-lang'),"
        " text: document.body.innerText})"
    )
    state = json.loads(str(raw))
    checks.check(state["lang"] == "zh-CN", "?lang=zh sets <html lang> to zh-CN", str(state["lang"]))
    checks.check("工具与产品" in state["text"], "?lang=zh renders Chinese section copy")
    checks.check("4 档三厂多 Agent 模型路由表" in state["text"], "?lang=zh renders Chinese writing titles")
    checks.check("2ThetaLab Studio — 商业视频" in state["text"], "?lang=zh renders the Studio tool card")
    checks.check(state["state"] == "zh", "?lang=zh sets the document language state", str(state["state"]))
    runtime_errors = page.console_errors()
    checks.check(not runtime_errors, "homepage renders without console errors", " | ".join(runtime_errors))


def check_studio_runtime(checks: Checks, page: ChromePage, base_url: str) -> None:
    checks.section("Studio runtime")
    page.set_viewport(1440, 900, False)
    page.navigate(base_url + "studio/index.html?lang=en")
    raw = page.evaluate(
        "JSON.stringify({"
        " title: document.title,"
        " text: document.body.innerText,"
        " lang: document.documentElement.lang,"
        " video: (function(){var v=document.querySelector('video');"
        "   return v ? {src: v.currentSrc, poster: v.getAttribute('poster'), error: v.error ? v.error.code : null,"
        "     readyState: v.readyState, controls: v.controls, preload: v.preload,"
        "     duration: isFinite(v.duration) ? v.duration : 0} : null;})()"
        "})"
    )
    state = json.loads(str(raw))
    checks.check("2ThetaLab Studio" in state["title"], "studio page title is set", state["title"])
    checks.check("24h AI Commercial" in state["text"], "studio hero renders in English")
    checks.check("$149" in state["text"] and "$299" in state["text"] and "$499" in state["text"], "studio pricing renders")
    checks.check(state["video"] is not None, "studio showreel video element exists")
    if state["video"]:
        video = state["video"]
        checks.check(str(video["src"]).endswith("studio/assets/noir-presso-15s.mp4"), "video loads the local MP4", str(video["src"]))
        checks.check(video["poster"] == "assets/noir-presso-poster.jpg", "video poster is the local frame", str(video["poster"]))
        checks.check(video["error"] is None, "video element reports no media error", str(video["error"]))
        checks.check(video["controls"] is True and video["preload"] == "metadata", "video exposes controls with metadata preload")
        checks.check(video["readyState"] >= 1, "video metadata is ready", str(video["readyState"]))

        deadline = time.time() + 5
        duration = video["duration"]
        while duration < 14 and time.time() < deadline:
            time.sleep(0.2)
            duration = float(
                page.evaluate(
                    "(function(){var v=document.querySelector('video');"
                    "return v && isFinite(v.duration) ? v.duration : 0;})()"
                )
                or 0
            )
        checks.check(duration >= 14, f"video duration is ~15s (found {duration:.1f}s)")

    errors = page.console_errors()
    checks.check(not errors, "studio renders without console errors", " | ".join(errors))

    page.navigate(base_url + "studio/index.html?lang=zh")
    raw = page.evaluate(
        "JSON.stringify({lang: document.documentElement.lang,"
        " state: document.documentElement.getAttribute('data-lang'),"
        " title: document.title, text: document.body.innerText})"
    )
    state = json.loads(str(raw))
    checks.check(state["lang"] == "zh-CN" and state["state"] == "zh", "studio ?lang=zh sets the Chinese state")
    checks.check("透明美元报价" in state["text"], "studio ?lang=zh renders Chinese pricing copy")
    checks.check("24 小时 AI 商业广告与发布片" in state["text"], "studio ?lang=zh renders the Chinese hero")
    errors = page.console_errors()
    checks.check(not errors, "studio Chinese mode renders without console errors", " | ".join(errors))


def take_screenshots(checks: Checks, page: ChromePage, base_url: str) -> None:
    checks.section("Screenshots")
    VERIFY_DIR.mkdir(exist_ok=True)
    shots = [
        ("desktop-en-1440.png", 1440, 900, "index.html?lang=en", False),
        ("desktop-zh-1440.png", 1440, 900, "index.html?lang=zh", False),
        ("mobile-en-390.png", 390, 844, "index.html?lang=en", True),
        ("studio-en-1440.png", 1440, 900, "studio/index.html?lang=en", False),
        ("studio-zh-1440.png", 1440, 900, "studio/index.html?lang=zh", False),
        ("studio-mobile-en-390.png", 390, 844, "studio/index.html?lang=en", True),
    ]
    for filename, width, height, path, mobile in shots:
        output = VERIFY_DIR / filename
        page.set_viewport(width, height, mobile)
        page.navigate(base_url + path)
        page.screenshot(output)
        try:
            actual = png_size(output)
        except (ValueError, FileNotFoundError) as error:
            checks.check(False, f"{filename} rendered", str(error))
            continue
        checks.check(actual == (width, height), f"{filename} is {width}x{height} (found {actual[0]}x{actual[1]})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify the 2ThetaLab static site.")
    parser.add_argument("--no-screenshots", action="store_true", help="skip Chrome rendering and screenshots")
    args = parser.parse_args()

    checks = Checks()
    print("2ThetaLab · Yiou — verification")
    print(f"Root: {ROOT}")
    check_static(checks)

    if not args.no_screenshots:
        if not CHROME.exists():
            checks.section("Screenshots")
            checks.check(False, f"Chrome found at {CHROME}")
        else:
            class QuietHandler(http.server.SimpleHTTPRequestHandler):
                def __init__(self, *args: object, **kwargs: object) -> None:
                    super().__init__(*args, directory=str(ROOT), **kwargs)

                def log_message(self, format: str, *arguments: object) -> None:
                    pass

            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base_url = f"http://127.0.0.1:{server.server_address[1]}/"
            try:
                with tempfile.TemporaryDirectory(prefix="2thetalab-verify-") as temp:
                    profile = Path(temp) / "chrome-profile"
                    page = ChromePage(profile)
                    try:
                        check_runtime(checks, page, base_url)
                        check_studio_runtime(checks, page, base_url)
                        take_screenshots(checks, page, base_url)
                    finally:
                        page.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=5)

    print("\n" + "-" * 56)
    passed = checks.total - checks.failed
    if checks.failed:
        print(f"FAIL — {passed}/{checks.total} checks passed")
        return 1
    print(f"PASS — {passed}/{checks.total} checks passed")
    if not args.no_screenshots:
        for name in (
            "desktop-en-1440.png",
            "desktop-zh-1440.png",
            "mobile-en-390.png",
            "studio-en-1440.png",
            "studio-zh-1440.png",
            "studio-mobile-en-390.png",
        ):
            print(f"  {VERIFY_DIR / name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
