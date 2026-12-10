#!/usr/bin/env python3
"""Quality gates and browser verification for 2thetalab.com."""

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
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERIFY_DIR = Path(os.environ.get("VERIFY_DIR", "/tmp/2thetalab-verify"))
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SITE = "https://2thetalab.com"
EP01 = "https://x.com/2thetalab/status/2130606508924944390"
PERSONAL_NAME = "Y" + "iou"

REQUIRED_FILES = [
    "CNAME",
    "index.html",
    "styles.css",
    "app.js",
    "favicon.svg",
    "og-card.png",
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
    "studio/index.html",
    "studio/styles.css",
    "studio/app.js",
    "studio/assets/noir-presso-15s.mp4",
    "studio/assets/noir-presso-poster.jpg",
    "studio/assets/shot1.jpg",
    "studio/assets/shot2.jpg",
    "freightdoc/index.html",
    "freightdoc/styles.css",
    "freightdoc/app.js",
    "freightdoc/favicon.svg",
    "freightdoc/data/bundles.json",
    "freightdoc/data/audits.json",
    "freightdoc/data/gpsr.json",
    "freightdoc/samples/ship1_electronics_la_bol.png",
    "freightdoc/samples/ship1_electronics_la_ci.png",
    "freightdoc/samples/ship1_electronics_la_pl.png",
    "freightdoc/samples/ship2_autoparts_rotterdam_bol.png",
    "freightdoc/samples/ship2_autoparts_rotterdam_ci.png",
    "freightdoc/samples/ship2_autoparts_rotterdam_pl.png",
]

FORBIDDEN_HOSTS = ["fonts.googleapis.com", "unpkg.com", "cdn.jsdelivr.net"]

FREIGHTDOC_SAMPLES = [
    "ship1_electronics_la_bol.png",
    "ship1_electronics_la_ci.png",
    "ship1_electronics_la_pl.png",
    "ship2_autoparts_rotterdam_bol.png",
    "ship2_autoparts_rotterdam_ci.png",
    "ship2_autoparts_rotterdam_pl.png",
]

FREIGHTDOC_FORBIDDEN_TERMS = re.compile(
    r"\b(?:xops|jarvis|crypto|opentrading|polymarket|inbox|compute|earn|content|ops)\b",
    re.IGNORECASE,
)

VERIFIED_URLS = {
    "https://x.com/2thetalab",
    EP01,
    "https://x.com/2thetalab/status/2129796093793964083",
    "https://x.com/2thetalab/status/2129629400434171941",
    "https://apify.com/lyizhou/apify-academic-pdf-markdown",
    "https://apify.com/lyizhou/shopify-store-intelligence",
    "https://apify.com/lyizhou/apify-bilibili-scraper",
    "https://rapidapi.com/yiouliu2333/api/bilibili-scraper-api1",
    "https://2thetalab.com/shoppulse/",
    "https://2thetalab.com/buywise/",
    "https://github.com/lyizhou",
    "https://github.com/lyizhou/blog",
    "https://github.com/lyizhou/shoppulse",
    "https://github.com/lyizhou/buywise",
    "https://github.com/lyizhou/rules",
    "https://github.com/lyizhou/openusage",
    "https://apify.com/lyizhou",
}

LAYER_TITLES = [
    "Plain-Text Memory Layer",
    "High-Noise Input &amp; Signal Bus",
    "Role-Based Agent Orchestration",
    "Engineering QA &amp; DOE Experiments",
    "Production Workloads &amp; Shipped Artifacts",
]

LAYER_STATUSES = ["EP.01 LIVE", "EP.02 NEXT", "DRAFTING", "DRAFTING", "6 TOOLS"]

WRITING_TITLES = [
    "Obsidian Is Dead, Long Live Plain Text",
    "4-Tier Multi-Vendor AI Agent Model Routing Matrix",
    "Orca + T3 Code Two-Layer Agent Architecture Upgrade",
    "2ThetaLab Engineering &amp; Research Notes",
]

TOOL_TOKENS = [
    "apify-academic-pdf-markdown",
    "shopify-store-intelligence",
    "apify-bilibili-scraper",
    "ShopPulse",
    "BuyWise",
    "2ThetaLab Studio",
]

REPO_TOKENS = ["lyizhou/blog", "lyizhou/shoppulse", "lyizhou/buywise", "lyizhou/rules", "lyizhou/openusage"]

FORBIDDEN_TERMS = re.compile(
    r"\b(?:xops|earn|content|jarvis|battery|crypto|opentrading|inbox|polymarket|compute|ops)\b",
    re.IGNORECASE,
)

PERSONAL_ALLOWLIST = [
    "yiouliu2333@gmail.com",
    "rapidapi.com/yiouliu2333",
]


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


class VisibleText(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("script", "style"):
            self.skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") and self.skip_depth:
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self.skip_depth and data.strip():
            self.parts.append(data.strip())


def visible_text(markup: str) -> str:
    parser = VisibleText()
    parser.feed(markup)
    return "\n".join(parser.parts)


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def extract_object(src: str, name: str) -> str:
    match = re.search(r"\n\s+" + re.escape(name) + r":\s*\{", src)
    if not match:
        raise ValueError(f"dictionary '{name}' not found")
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


def dict_values(block: str) -> list[str]:
    return re.findall(r':\s*"((?:[^"\\]|\\.)*)"', block)


def local_target(ref: str, base: Path) -> Path | None:
    clean = ref.split("#", 1)[0].split("?", 1)[0].strip()
    if not clean:
        return None
    target = (ROOT / clean.lstrip("/")) if clean.startswith("/") else (base / clean)
    if target.is_dir():
        target = target / "index.html"
    return target


def local_refs(markup: str) -> list[str]:
    return [
        ref
        for ref in re.findall(r'(?:href|src)="([^"]+)"', markup)
        if not ref.startswith(("#", "http://", "https://", "mailto:", "data:", "tel:"))
    ]


def meta_content(markup: str, attribute: str, name: str) -> str | None:
    match = re.search(
        rf'<meta\s+{re.escape(attribute)}="{re.escape(name)}"\s+content="([^"]*)"',
        markup,
    )
    return match.group(1) if match else None


def check_static(checks: Checks) -> None:
    index_html = (ROOT / "index.html").read_text(encoding="utf-8")
    studio_html = (ROOT / "studio/index.html").read_text(encoding="utf-8")
    app_source = (ROOT / "app.js").read_text(encoding="utf-8")
    studio_source = (ROOT / "studio/app.js").read_text(encoding="utf-8")

    checks.section("Safety and assets")
    checks.check((ROOT / "CNAME").read_text(encoding="utf-8").strip() == "2thetalab.com", "CNAME is exactly 2thetalab.com")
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

    checks.section("Brand and privacy boundary")
    scan_files = [
        "index.html",
        "app.js",
        "styles.css",
        "studio/index.html",
        "studio/app.js",
        "studio/styles.css",
        "llms.txt",
        "README.md",
        "robots.txt",
        "sitemap.xml",
        "scripts/build_og.py",
    ]
    personal_hits: list[str] = []
    for name in scan_files:
        path = ROOT / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for allowed in PERSONAL_ALLOWLIST:
            text = text.replace(allowed, "")
        for line_number, line in enumerate(text.splitlines(), 1):
            if re.search(PERSONAL_NAME, line, re.IGNORECASE):
                personal_hits.append(f"{name}:{line_number}: {line.strip()[:120]}")
    checks.check(
        not personal_hits,
        "no personal brand name remains outside the legacy contact email and external account handle",
        " | ".join(personal_hits),
    )
    checks.check(PERSONAL_NAME + " —" not in index_html and PERSONAL_NAME + " —" not in studio_html, "no personal-name masthead remains")

    forbidden_hits: list[str] = []
    for name in ("llms.txt", "README.md"):
        path = ROOT / name
        if path.is_file():
            for match in FORBIDDEN_TERMS.finditer(path.read_text(encoding="utf-8")):
                forbidden_hits.append(f"{name}: {match.group(0)}")
    for name in ("index.html", "studio/index.html"):
        text = visible_text((ROOT / name).read_text(encoding="utf-8"))
        for match in FORBIDDEN_TERMS.finditer(text):
            forbidden_hits.append(f"{name}: {match.group(0)}")
    for name, source in (("app.js", app_source), ("studio/app.js", studio_source)):
        for value in dict_values(extract_object(source, "en")) + dict_values(extract_object(source, "zh")):
            for match in FORBIDDEN_TERMS.finditer(value):
                forbidden_hits.append(f"{name}: {match.group(0)}")
    checks.check(not forbidden_hits, "no internal bot names or codenames leak into public copy", " | ".join(forbidden_hits))

    legacy_domain = "lyizhou" + ".github" + ".io"
    old_domain_hits = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() in {".png", ".jpg", ".mp4", ".ico"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if legacy_domain in text:
            old_domain_hits.append(str(path.relative_to(ROOT)))
    checks.check(not old_domain_hits, "no legacy site-domain references remain", ", ".join(old_domain_hits))

    checks.section("SEO and GEO metadata")
    checks.check(
        '<link rel="canonical" href="https://2thetalab.com/">' in index_html,
        "homepage canonical points at 2thetalab.com",
    )
    checks.check(
        '<link rel="canonical" href="https://2thetalab.com/studio/">' in studio_html,
        "studio canonical points at 2thetalab.com/studio/",
    )
    for lang, url in (
        ("en", "https://2thetalab.com/"),
        ("zh-CN", "https://2thetalab.com/?lang=zh"),
        ("x-default", "https://2thetalab.com/"),
    ):
        checks.check(
            f'<link rel="alternate" hreflang="{lang}" href="{url}">' in index_html,
            f"hreflang {lang} is present",
        )
    checks.check(
        '<meta property="og:image" content="https://2thetalab.com/og-card.png">' in index_html,
        "og:image points at the new 1200x630 card",
    )
    checks.check(
        '<meta name="twitter:image" content="https://2thetalab.com/og-card.png">' in index_html,
        "twitter:image points at the new card",
    )
    title = re.search(r"<title>(.*?)</title>", index_html, re.S)
    description = meta_content(index_html, "name", "description")
    checks.check(title is not None and "Personal Agent OS" in title.group(1), "static English title names Personal Agent OS")
    checks.check(
        description is not None and all(term in description for term in ("Personal Agent OS", "AI Agent Workflow", "Plain Text PKM")),
        "static English description covers the three primary search themes",
        str(description),
    )

    json_blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', index_html, re.S
    )
    graph: list[dict] = []
    parse_error = ""
    for block in json_blocks:
        try:
            payload = json.loads(block)
            graph.extend(payload.get("@graph", [payload]))
        except json.JSONDecodeError as error:
            parse_error = str(error)
    types = {item.get("@type") for item in graph}
    checks.check(bool(json_blocks) and not parse_error, "JSON-LD parses cleanly", parse_error)
    checks.check({"Organization", "WebSite", "SoftwareApplication"}.issubset(types), "JSON-LD @graph has Organization + WebSite + SoftwareApplication", ", ".join(sorted(str(item) for item in types)))
    organization = next((item for item in graph if item.get("@type") == "Organization"), {})
    checks.check(
        organization.get("name") == "2ThetaLab"
        and organization.get("url") == "https://2thetalab.com"
        and organization.get("sameAs") == ["https://x.com/2thetalab", "https://github.com/lyizhou"],
        "Organization entity uses the 2ThetaLab brand and canonical sameAs links",
    )
    checks.check("Person" not in types, "JSON-LD does not expose a Person entity")

    sitemap_path = ROOT / "sitemap.xml"
    sitemap_ok = True
    locs: set[str] = set()
    lastmods: set[str] = set()
    try:
        tree = ET.parse(sitemap_path)
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {node.text or "" for node in tree.getroot().findall("sm:url/sm:loc", namespace)}
        lastmods = {node.text or "" for node in tree.getroot().findall("sm:url/sm:lastmod", namespace)}
    except ET.ParseError as error:
        sitemap_ok = False
        checks.check(False, "sitemap.xml parses as XML", str(error))
    if sitemap_ok:
        checks.check(True, "sitemap.xml parses as XML")
        checks.check(
            locs == {"https://2thetalab.com/", "https://2thetalab.com/studio/", "https://2thetalab.com/freightdoc/"},
            "sitemap lists homepage, /studio/ and /freightdoc/",
            ", ".join(sorted(locs)),
        )
        checks.check(lastmods == {"2026-12-09", "2026-12-10"}, "sitemap lastmod covers existing pages and /freightdoc/", ", ".join(sorted(lastmods)))

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    checks.check("Allow: /" in robots and "Sitemap: https://2thetalab.com/sitemap.xml" in robots, "robots.txt allows the site and points at the new sitemap")

    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    llms_required = [
        "2θ Lab (2ThetaLab)",
        "Personal Agent OS",
        *[title.replace("&amp;", "&") for title in LAYER_TITLES],
        "Academic Paper & PDF → Markdown API",
        "Shopify Store Intelligence API",
        "Bilibili Scraper API",
        "ShopPulse",
        "BuyWise",
        "2ThetaLab Studio",
        "FreightDoc Guard",
        "https://2thetalab.com/freightdoc/",
        "Open Source (5 public repositories)",
        EP01,
    ]
    missing_llms = [token for token in llms_required if token not in llms]
    checks.check(not missing_llms, "llms.txt indexes the brand, five layers, Ep.01, six tools, studio, FreightDoc demo, and repos", ", ".join(missing_llms))

    checks.section("Bilingual dictionary")
    html_keys = set(re.findall(r'data-i18n="([^"]+)"', index_html))
    en_keys = dict_keys(extract_object(app_source, "en"))
    zh_keys = dict_keys(extract_object(app_source, "zh"))
    checks.check(bool(html_keys), f"index.html declares {len(html_keys)} data-i18n keys")
    checks.check(not sorted(html_keys - en_keys), "every index data-i18n key exists in en", ", ".join(sorted(html_keys - en_keys)))
    checks.check(not sorted(html_keys - zh_keys), "every index data-i18n key exists in zh", ", ".join(sorted(html_keys - zh_keys)))
    checks.check(en_keys == zh_keys, f"index en/zh key parity ({len(en_keys)} keys)")
    checks.check(
        {"meta.title", "meta.description", "contact.copied"}.issubset(en_keys),
        "runtime SEO keys are present in both dictionaries",
    )

    studio_keys = set(re.findall(r'data-i18n="([^"]+)"', studio_html))
    studio_aria_keys = set(re.findall(r'data-i18n-aria="([^"]+)"', studio_html))
    studio_en = dict_keys(extract_object(studio_source, "en"))
    studio_zh = dict_keys(extract_object(studio_source, "zh"))
    checks.check(not sorted(studio_keys - studio_en), "every studio data-i18n key exists in en", ", ".join(sorted(studio_keys - studio_en)))
    checks.check(not sorted(studio_keys - studio_zh), "every studio data-i18n key exists in zh", ", ".join(sorted(studio_keys - studio_zh)))
    checks.check(studio_aria_keys.issubset(studio_en) and studio_aria_keys.issubset(studio_zh), "every studio data-i18n-aria key exists in en/zh")
    checks.check(studio_en == studio_zh, f"studio en/zh key parity ({len(studio_en)} keys)")

    checks.section("Content and assets")
    checks.check('data-i18n="hero.title">Building a Personal Agent OS in public.</h1>' in index_html, "static English H1 is the PAO statement")
    checks.check("正在公开构建一套 Personal Agent OS。" in app_source, "Chinese H1 is the PAO statement")
    checks.check(EP01 in index_html and 'href="#architecture"' in index_html, "hero CTAs point at Ep.01 and the architecture map")
    checks.check(all(token in index_html for token in ("Personal Agent OS", "Ep.01 Live", "6 Shipped", "Plain Text · Git · CLI")), "meta strip carries all four PAO values")
    checks.check(index_html.count('class="layer-card"') == 5, "architecture map has exactly five layer cards")
    checks.check(all(title in index_html for title in LAYER_TITLES), "all five layer titles are present", ", ".join(title for title in LAYER_TITLES if title not in index_html))
    checks.check(all(status in index_html for status in LAYER_STATUSES), "all five layer status labels are present")
    checks.check(re.search(r'href="https://x\.com/2thetalab/status/2130606508924944390"[^>]*>.*?EP\.01 LIVE', index_html, re.S) is not None, "L1 links to Ep.01 on X")
    checks.check('class="layer-card" data-level="5" style="--fill:5" href="#artifacts"' in index_html, "L5 anchors to the artifacts section")
    checks.check('id="architecture"' in index_html and 'id="artifacts"' in index_html, "architecture and artifacts anchors exist")
    checks.check(all(title in index_html for title in WRITING_TITLES), "Ep.01 plus all three original articles are present")
    checks.check(index_html.index("Obsidian Is Dead, Long Live Plain Text") < index_html.index("4-Tier Multi-Vendor AI Agent Model Routing Matrix"), "Ep.01 is listed first in Writing & Series")
    checks.check("EP.01 · PINNED" in index_html, "Ep.01 is marked EP.01 · PINNED")
    checks.check(all(token in index_html for token in TOOL_TOKENS), "all six shipped tools and Studio remain", ", ".join(token for token in TOOL_TOKENS if token not in index_html))
    checks.check(all(token in index_html for token in REPO_TOKENS), "all five open-source repositories remain", ", ".join(token for token in REPO_TOKENS if token not in index_html))
    checks.check('data-kind="fork"' in index_html and "FORK" in index_html, "the fork repository is still labelled")
    checks.check("PAO architecture conversations" in index_html and "PAO 架构交流" in app_source, "contact copy explicitly opens PAO architecture and workflow collaboration")

    checks.section("Links and local assets")
    collector = LinkCollector()
    collector.feed(index_html)
    collector.feed(studio_html)
    external = [link for link in collector.links if not str(link["href"]).startswith("#")]
    bad_schemes: list[str] = []
    bad_urls: list[str] = []
    bad_rel: list[str] = []
    bad_local: list[str] = []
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
    checks.check(not bad_urls, "all external links match the verified destination list", ", ".join(bad_urls))
    checks.check(not bad_local, "all in-site links resolve to files", ", ".join(bad_local))
    checks.check(not bad_rel, "all target=_blank links use rel=noopener noreferrer", ", ".join(bad_rel))
    checks.check('href="/studio/"' in index_html, "homepage links to /studio/")

    for page, markup, base in (
        ("index.html", index_html, ROOT),
        ("studio/index.html", studio_html, ROOT / "studio"),
    ):
        missing_refs = [ref for ref in local_refs(markup) if not (local_target(ref, base) and local_target(ref, base).is_file())]
        checks.check(not missing_refs, f"all local href/src references resolve in {page}", ", ".join(missing_refs))

    runtime = "\n".join(
        (ROOT / name).read_text(encoding="utf-8")
        for name in ("index.html", "styles.css", "app.js", "studio/index.html", "studio/styles.css", "studio/app.js")
    )
    found_hosts = [host for host in FORBIDDEN_HOSTS if host in runtime]
    checks.check(not found_hosts, "zero forbidden CDN scripts/fonts", ", ".join(found_hosts))
    script_sources = re.findall(r'<script[^>]+src="([^"]+)"', index_html + studio_html)
    checks.check(all(not source.startswith(("http://", "https://", "//")) for source in script_sources), "all scripts are local", ", ".join(script_sources))

    checks.section("Studio page")
    video_tag = re.search(r"<video[^>]*>", studio_html, re.S)
    video_markup = video_tag.group(0) if video_tag else ""
    checks.check(
        all(token in video_markup for token in ("controls", "playsinline", 'preload="metadata"', 'poster="assets/noir-presso-poster.jpg"')),
        "showreel keeps native video controls, poster, and metadata preload",
    )
    checks.check('<source src="assets/noir-presso-15s.mp4" type="video/mp4">' in studio_html, "showreel points at the local 15s MP4")
    checks.check("https://2thetalab.com/studio/assets/noir-presso-poster.jpg" in studio_html, "studio social image uses the new domain")
    checks.check("https://2thetalab.com/studio/" in studio_html, "studio JSON-LD uses the new domain")
    checks.check(all(token in studio_html for token in ('$299', '$1,490', '$2,990')), "all three studio retainer tiers remain")
    check_freightdoc_static(checks)


def check_freightdoc_static(checks: Checks) -> None:
    demo = ROOT / "freightdoc"
    index_html = (demo / "index.html").read_text(encoding="utf-8")
    styles = (demo / "styles.css").read_text(encoding="utf-8")
    app_source = (demo / "app.js").read_text(encoding="utf-8")
    bundles_payload = json.loads((demo / "data/bundles.json").read_text(encoding="utf-8"))
    audits_payload = json.loads((demo / "data/audits.json").read_text(encoding="utf-8"))
    gpsr_payload = json.loads((demo / "data/gpsr.json").read_text(encoding="utf-8"))

    checks.section("FreightDoc demo · static")
    checks.check(
        '<link rel="canonical" href="https://2thetalab.com/freightdoc/">' in index_html,
        "freightdoc canonical points at 2thetalab.com/freightdoc/",
    )
    checks.check(
        'href="https://2thetalab.com/"' in index_html and "Back to 2ThetaLab" in index_html,
        "freightdoc links back to the 2ThetaLab homepage",
    )
    title = re.search(r"<title>(.*?)</title>", index_html, re.S)
    description = meta_content(index_html, "name", "description")
    checks.check(title is not None and "FreightDoc Guard" in title.group(1), "freightdoc title names FreightDoc Guard")
    checks.check(
        description is not None and all(term in description for term in ("Bill of Lading", "Commercial Invoice", "Packing List", "GPSR")),
        "freightdoc description covers the 3-way check and GPSR",
        str(description),
    )
    checks.check(
        meta_content(index_html, "property", "og:url") == "https://2thetalab.com/freightdoc/"
        and meta_content(index_html, "property", "og:image") == "https://2thetalab.com/og-card.png",
        "freightdoc OG metadata points at its canonical URL and social card",
    )
    checks.check(
        '<meta name="twitter:card" content="summary_large_image">' in index_html
        and meta_content(index_html, "name", "twitter:image") == "https://2thetalab.com/og-card.png",
        "freightdoc Twitter card metadata is complete",
    )
    json_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', index_html, re.S)
    jsonld_ok = False
    try:
        payload = json.loads(json_blocks[0]) if json_blocks else {}
        jsonld_ok = payload.get("@type") == "SoftwareApplication" and payload.get("url") == "https://2thetalab.com/freightdoc/"
    except json.JSONDecodeError:
        jsonld_ok = False
    checks.check(jsonld_ok, "freightdoc JSON-LD is a SoftwareApplication on the canonical URL")

    actual_samples = sorted(path.name for path in (demo / "samples").glob("*.png"))
    checks.check(actual_samples == sorted(FREIGHTDOC_SAMPLES), "freightdoc ships exactly the six sample scans", ", ".join(actual_samples))
    dimensions = [png_size(demo / "samples" / name) for name in FREIGHTDOC_SAMPLES]
    checks.check(all(size == (1240, 1754) for size in dimensions), "all six FreightDoc samples are 1240x1754 PNGs", str(dimensions))

    bundles = bundles_payload.get("bundles", [])
    checks.check(
        len(bundles) == 2 and all(len(bundle.get("documents", [])) == 3 for bundle in bundles),
        "freightdoc bundle data carries two 3-document shipments",
        str([len(bundle.get("documents", [])) for bundle in bundles]),
    )
    by_id = {audit["bundle"]["id"]: audit for audit in audits_payload.get("audits", [])}
    first = by_id.get("ship1_electronics_la", {})
    second = by_id.get("ship2_autoparts_rotterdam", {})
    checks.check(
        first.get("summary", {}).get("verdict") == "HOLD"
        and first.get("summary", {}).get("discrepancies") == 5
        and first.get("summary", {}).get("risk_exposure_usd") == 5825
        and first.get("summary", {}).get("by_severity") == {"CRITICAL": 2, "HIGH": 2, "WARNING": 1},
        "ship1 audit matches engine: HOLD, 5 findings, $5,825",
        str(first.get("summary")),
    )
    checks.check(
        second.get("summary", {}).get("verdict") == "HOLD"
        and second.get("summary", {}).get("discrepancies") == 5
        and second.get("summary", {}).get("risk_exposure_usd") == 8200
        and second.get("summary", {}).get("by_severity") == {"CRITICAL": 3, "HIGH": 2, "WARNING": 0},
        "ship2 audit matches engine: HOLD, 5 findings, $8,200",
        str(second.get("summary")),
    )
    checks.check(
        all(len(audit.get("field_matrix", [])) == 12 and len(audit.get("documents", [])) == 3 for audit in (first, second)),
        "both FreightDoc audits carry the 12-field matrix and 3 documents",
    )
    gpsr_audit = gpsr_payload.get("audit", {})
    checks.check(
        gpsr_payload.get("sample", {}).get("product_name") == "VOLTEDGE 2000 Portable Power Station"
        and gpsr_audit.get("status") == "NOT_READY"
        and gpsr_audit.get("score") == 16
        and len(gpsr_audit.get("findings", [])) == 6
        and gpsr_audit.get("summary", {}).get("checks_passed") == 3,
        "GPSR sample matches engine: NOT_READY, 16/100, 6 findings",
        str(gpsr_audit.get("summary")),
    )

    runtime = index_html + styles + app_source
    found_hosts = [host for host in FORBIDDEN_HOSTS if host in runtime]
    checks.check(not found_hosts, "freightdoc has zero forbidden CDN scripts/fonts", ", ".join(found_hosts))
    script_sources = re.findall(r'<script[^>]+src="([^"]+)"', index_html)
    checks.check(all(not source.startswith(("http://", "https://", "//")) for source in script_sources), "all FreightDoc scripts are local", ", ".join(script_sources))
    missing_refs = [
        ref for ref in local_refs(index_html)
        if not (local_target(ref, demo) and local_target(ref, demo).is_file())
    ]
    checks.check(not missing_refs, "all FreightDoc local href/src references resolve", ", ".join(missing_refs))

    personal_hits: list[str] = []
    for name in ("index.html", "app.js", "styles.css", "data/bundles.json", "data/audits.json", "data/gpsr.json"):
        text = (demo / name).read_text(encoding="utf-8")
        for allowed in PERSONAL_ALLOWLIST:
            text = text.replace(allowed, "")
        for line_number, line in enumerate(text.splitlines(), 1):
            if re.search(PERSONAL_NAME, line, re.IGNORECASE):
                personal_hits.append(f"freightdoc/{name}:{line_number}: {line.strip()[:120]}")
    checks.check(not personal_hits, "freightdoc carries no personal brand name outside the pilot email", " | ".join(personal_hits))

    forbidden_hits: list[str] = []
    for name in ("data/bundles.json", "data/audits.json", "data/gpsr.json"):
        text = (demo / name).read_text(encoding="utf-8")
        forbidden_hits.extend(f"freightdoc/{name}: {match.group(0)}" for match in FREIGHTDOC_FORBIDDEN_TERMS.finditer(text))
    for match in FREIGHTDOC_FORBIDDEN_TERMS.finditer(visible_text(index_html)):
        forbidden_hits.append(f"freightdoc/index.html: {match.group(0)}")
    checks.check(not forbidden_hits, "freightdoc carries no internal bot names or codenames", " | ".join(forbidden_hits))


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def http_json(port: int, path: str, method: str = "GET") -> dict:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method)
    with opener.open(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def http_status(url: str) -> int:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(url, method="GET")
    with opener.open(request, timeout=10) as response:
        response.read(64)
        return int(response.status)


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
        deadline = time.time() + 15
        while time.time() < deadline:
            href = str(self.evaluate("location.href") or "")
            ready = self.evaluate("document.readyState")
            if href == url and ready == "complete":
                break
            time.sleep(0.1)
        time.sleep(0.6)

    def error_report(self) -> tuple[list[str], list[str]]:
        console_errors: list[str] = []
        page_errors: list[str] = []
        for event in self.ws.events:
            method = event.get("method")
            params = event.get("params", {})
            if method == "Runtime.exceptionThrown":
                details = params.get("exceptionDetails", {})
                exception = details.get("exception", {})
                page_errors.append(str(exception.get("description") or details.get("text") or "uncaught exception"))
            elif method == "Runtime.consoleAPICalled":
                if params.get("type") == "error":
                    args = params.get("args", [])
                    text = " ".join(str(arg.get("value", arg.get("description", ""))) for arg in args)
                    console_errors.append(text or "console.error")
            elif method == "Log.entryAdded":
                entry = params.get("entry", {})
                if entry.get("level") == "error":
                    console_errors.append(str(entry.get("text") or entry.get("url") or "console error"))
        return console_errors, page_errors

    def screenshot(self, output: Path) -> None:
        result = self.ws.command(
            "Page.captureScreenshot",
            {"format": "png", "fromSurface": True, "captureBeyondViewport": False},
        )
        output.write_bytes(base64.b64decode(result["data"]))

    def full_page_screenshot(self, output: Path, width: int) -> None:
        metrics = self.ws.command("Page.getLayoutMetrics")
        content_size = metrics.get("cssContentSize", {})
        height = min(int(content_size.get("height", 900)), 12000)
        result = self.ws.command(
            "Page.captureScreenshot",
            {
                "format": "png",
                "fromSurface": True,
                "captureBeyondViewport": True,
                "clip": {"x": 0, "y": 0, "width": width, "height": height, "scale": 1},
            },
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


def page_state(page: ChromePage) -> dict:
    raw = page.evaluate(
        "JSON.stringify({"
        " lang: document.documentElement.lang,"
        " state: document.documentElement.getAttribute('data-lang'),"
        " title: document.title,"
        " description: (document.querySelector('meta[name=description]') || {}).content || '',"
        " text: document.body.innerText,"
        " scrollWidth: document.documentElement.scrollWidth,"
        " innerWidth: window.innerWidth,"
        " imagesOk: Array.prototype.every.call(document.images, function (img) { return img.complete && img.naturalWidth > 0; })"
        "})"
    )
    return json.loads(str(raw))


def check_runtime(checks: Checks, page: ChromePage, base_url: str) -> None:
    checks.section("Runtime HTTP")
    for path in (
        "",
        "studio/",
        "freightdoc/",
        "freightdoc/data/bundles.json",
        "freightdoc/data/audits.json",
        "freightdoc/data/gpsr.json",
        "freightdoc/app.js",
        "freightdoc/styles.css",
        "freightdoc/samples/ship1_electronics_la_bol.png",
        "llms.txt",
        "sitemap.xml",
        "robots.txt",
        "og-card.png",
        "favicon.svg",
        "styles.css",
        "app.js",
    ):
        try:
            status = http_status(base_url + path)
        except OSError as error:
            status = 0
            checks.check(False, f"/{path} returns HTTP 200", str(error))
            continue
        checks.check(status == 200, f"/{path} returns HTTP 200 (found {status})")

    checks.section("Runtime language and SEO")
    page.set_viewport(1440, 900, False)
    page.navigate(base_url)
    page.evaluate("localStorage.clear()")
    page.navigate(base_url + "index.html")
    state = page_state(page)
    checks.check(state["lang"] == "en" and state["state"] == "en", "default state is English")
    checks.check("Building a Personal Agent OS in public." in state["text"], "English H1 renders")
    checks.check("Personal Agent OS" in state["title"] and "Personal Agent OS" in state["description"], "English title and description are SEO-complete")
    checks.check("Plain-Text Memory Layer" in state["text"] and "Obsidian Is Dead" in state["text"], "English architecture and writing copy render")
    checks.check(state["imagesOk"], "all homepage images are loaded")
    checks.check(state["scrollWidth"] <= state["innerWidth"] + 1, f"desktop has no horizontal overflow ({state['scrollWidth']} <= {state['innerWidth']})")

    page.evaluate("document.querySelector('[data-lang-btn=zh]').click()")
    time.sleep(0.25)
    state = page_state(page)
    checks.check(state["lang"] == "zh-CN" and state["state"] == "zh", "EN -> 中文 button switches the document language")
    checks.check("正在公开构建一套 Personal Agent OS。" in state["text"], "Chinese H1 renders after the button switch")
    checks.check("正在公开构建" in state["title"], "Chinese title updates at runtime", state["title"])
    checks.check("纯文本记忆底座" in state["text"] and "Obsidian 已死" in state["text"], "Chinese architecture and writing copy render")
    checks.check("产物与工具" in state["text"] and "开源项目" in state["text"] and "PAO 架构交流" in state["text"], "all Chinese sections switch")

    page.evaluate("document.querySelector('[data-lang-btn=en]').click()")
    time.sleep(0.25)
    state = page_state(page)
    checks.check(state["lang"] == "en" and "Building a Personal Agent OS in public." in state["text"], "中文 -> EN button switches back")

    page.navigate(base_url + "?lang=zh")
    state = page_state(page)
    checks.check(state["lang"] == "zh-CN" and "正在公开构建一套 Personal Agent OS。" in state["text"], "?lang=zh initializes the Chinese page")
    checks.check("2θ Lab" in state["text"] and PERSONAL_NAME not in state["text"], "visible page carries the 2θ Lab brand and no personal masthead")

    checks.section("Runtime architecture and links")
    layer_state = page.evaluate(
        "JSON.stringify({"
        " count: document.querySelectorAll('.layer-card').length,"
        " l1: document.querySelector('.layer-card[data-level=\"1\"]').getAttribute('href'),"
        " l1target: document.querySelector('.layer-card[data-level=\"1\"]').getAttribute('target'),"
        " l5: document.querySelector('.layer-card[data-level=\"5\"]').getAttribute('href'),"
        " l5target: !!document.getElementById('artifacts'),"
        " statuses: Array.prototype.map.call(document.querySelectorAll('.layer-status'), function (node) { return node.textContent.trim().split(' ')[0]; })"
        "})"
    )
    layers = json.loads(str(layer_state))
    checks.check(layers["count"] == 5, "five layer cards exist at runtime", str(layers["count"]))
    checks.check(layers["l1"] == EP01, "L1 href points at Ep.01 on X", str(layers["l1"]))
    checks.check(layers["l1target"] == "_blank", "L1 opens in a new tab", str(layers["l1target"]))
    checks.check(layers["l5"] == "#artifacts" and layers["l5target"], "L5 anchors to the existing artifacts section")
    page.evaluate("document.querySelector('.layer-card[data-level=\"5\"]').click()")
    time.sleep(0.2)
    checks.check(page.evaluate("window.location.hash") == "#artifacts", "clicking L5 moves the page to #artifacts")

    page.evaluate("document.querySelector('[data-filter=fork]').click()")
    time.sleep(0.15)
    visible_repos = page.evaluate("document.querySelectorAll('.repo-row:not([hidden])').length")
    checks.check(visible_repos == 1, "fork filter still isolates the one fork", str(visible_repos))
    page.evaluate("document.querySelector('[data-filter=all]').click()")

    console_errors, page_errors = page.error_report()
    checks.check(not console_errors and not page_errors, "console.error = 0 and pageerror = 0", " | ".join(console_errors + page_errors))


def check_studio_runtime(checks: Checks, page: ChromePage, base_url: str) -> None:
    checks.section("Studio runtime")
    page.set_viewport(1440, 900, False)
    page.navigate(base_url + "studio/?lang=en")
    raw = page.evaluate(
        "JSON.stringify({"
        " title: document.title,"
        " text: document.body.innerText,"
        " lang: document.documentElement.lang,"
        " imagesOk: Array.prototype.every.call(document.images, function (img) { return img.complete && img.naturalWidth > 0; }),"
        " video: (function(){var v=document.querySelector('video');"
        "   return v ? {src: v.currentSrc, poster: v.getAttribute('poster'), error: v.error ? v.error.code : null,"
        "     readyState: v.readyState, controls: v.controls, preload: v.preload,"
        "     duration: isFinite(v.duration) ? v.duration : 0} : null;})()"
        "})"
    )
    state = json.loads(str(raw))
    checks.check("2ThetaLab Studio" in state["title"], "studio title is set", state["title"])
    checks.check("Weekly ad hooks." in state["text"], "studio hero renders in English")
    checks.check("$299" in state["text"] and "$1,490" in state["text"] and "$2,990" in state["text"], "studio pricing renders")
    checks.check(state["imagesOk"], "all studio images are loaded")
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

    console_errors, page_errors = page.error_report()
    checks.check(not console_errors and not page_errors, "studio console.error = 0 and pageerror = 0", " | ".join(console_errors + page_errors))

    page.navigate(base_url + "studio/?lang=zh")
    state = page_state(page)
    checks.check(state["lang"] == "zh-CN" and state["state"] == "zh", "studio ?lang=zh sets the Chinese state")
    checks.check("三档产品化创意方案" in state["text"], "studio Chinese pricing copy renders")
    checks.check("每周新创意，告别 $10k 棚拍。" in state["text"], "studio Chinese hero renders")
    checks.check(state["scrollWidth"] <= state["innerWidth"] + 1, f"desktop studio has no horizontal overflow ({state['scrollWidth']} <= {state['innerWidth']})")
    console_errors, page_errors = page.error_report()
    checks.check(not console_errors and not page_errors, "studio Chinese mode console.error = 0 and pageerror = 0", " | ".join(console_errors + page_errors))


def wait_for_value(page: ChromePage, expression: str, timeout: float = 12.0) -> object:
    deadline = time.time() + timeout
    value: object = None
    while time.time() < deadline:
        value = page.evaluate(expression)
        if value:
            return value
        time.sleep(0.1)
    return value


def check_freightdoc_runtime(checks: Checks, page: ChromePage, base_url: str) -> None:
    checks.section("FreightDoc runtime")
    page.set_viewport(1440, 900, False)
    page.navigate(base_url + "freightdoc/")
    wait_for_value(page, "Boolean(window.FreightDocDemo && window.FreightDocDemo.isReady())")

    raw = page.evaluate(
        "JSON.stringify({"
        " title: document.title,"
        " text: document.body.innerText,"
        " findings: document.querySelectorAll('.finding-card').length,"
        " matrixRows: document.querySelectorAll('#matrix tbody tr').length,"
        " docTabs: document.querySelectorAll('.doc-tab').length,"
        " samplesLoaded: window.FreightDocDemo.state.samplesLoaded,"
        " samplesReady: window.FreightDocDemo.state.samplesReady,"
        " imagesOk: Array.prototype.every.call(document.images, function (img) { return img.complete && img.naturalWidth > 0; }),"
        " gpsr: (function () { var r = window.FreightDocDemo.gpsr(); return r ? {score: r.score, status: r.status, findings: r.findings.length, checks: r.summary.checks_passed} : null; })(),"
        " scrollWidth: document.documentElement.scrollWidth,"
        " innerWidth: window.innerWidth"
        "})"
    )
    state = json.loads(str(raw))
    checks.check("FreightDoc Guard" in state["title"], "freightdoc title is set", state["title"])
    checks.check("HOLD" in state["text"] and "$5,825" in state["text"], "freightdoc renders HOLD with $5,825 exposure")
    checks.check(state["findings"] == 5, "freightdoc renders 5 findings", str(state["findings"]))
    checks.check(state["matrixRows"] == 12, "freightdoc renders the 12-field matrix", str(state["matrixRows"]))
    checks.check(state["docTabs"] == 3, "freightdoc exposes BOL, invoice and packing-list tabs", str(state["docTabs"]))
    checks.check(state["samplesReady"] and state["samplesLoaded"] == 6, "all 6 FreightDoc sample PNGs load", str(state["samplesLoaded"]))
    checks.check(state["imagesOk"], "all visible FreightDoc images are loaded")
    checks.check(
        state["gpsr"] is not None
        and state["gpsr"]["score"] == 16
        and state["gpsr"]["status"] == "NOT_READY"
        and state["gpsr"]["findings"] == 6
        and state["gpsr"]["checks"] == 3,
        "GPSR sample renders 16/100 with 6 findings",
        str(state["gpsr"]),
    )
    checks.check(
        state["scrollWidth"] <= state["innerWidth"] + 1,
        f"freightdoc desktop has no horizontal overflow ({state['scrollWidth']} <= {state['innerWidth']})",
    )

    page.evaluate("(function () { var b = document.querySelector('.finding-card [data-locate]'); if (b) b.click(); return true; })()")
    time.sleep(1.0)
    locate_raw = page.evaluate(
        "JSON.stringify({"
        " zoom: (document.getElementById('docStage') || {}).style ? document.getElementById('docStage').style.width : '',"
        " activeBoxes: document.querySelectorAll('.doc-box.active').length,"
        " activeId: window.FreightDocDemo.state.active,"
        " activeDoc: window.FreightDocDemo.state.doc"
        "})"
    )
    locate = json.loads(str(locate_raw))
    checks.check(
        locate["zoom"] == "155%" and locate["activeBoxes"] >= 1 and bool(locate["activeId"]),
        "clicking Locate zooms to 155% and activates the source box",
        str(locate),
    )

    report_raw = page.evaluate(
        "JSON.stringify((function () {"
        " var j = JSON.parse(window.FreightDocDemo.reportJson());"
        " var h = window.FreightDocDemo.reportHtml();"
        " return {"
        "   discrepancies: j.discrepancies.length,"
        "   exposure: j.summary.risk_exposure_usd,"
        "   htmlTitle: h.indexOf('3-Way Document Audit') >= 0,"
        "   appendix: h.indexOf('Grounding appendix') >= 0,"
        "   boxes: h.indexOf('[x, y, w, h]') >= 0"
        " };"
        "})())"
    )
    report = json.loads(str(report_raw))
    checks.check(
        report["discrepancies"] == 5 and report["exposure"] == 5825 and report["htmlTitle"] and report["appendix"] and report["boxes"],
        "client-side HTML and JSON reports carry findings and grounding appendix",
        str(report),
    )

    page.evaluate("document.querySelectorAll('.bundle-tab')[1].click()")
    wait_for_value(
        page,
        "Boolean(window.FreightDocDemo.state.bundle"
        " && window.FreightDocDemo.state.bundle.id === 'ship2_autoparts_rotterdam'"
        " && window.FreightDocDemo.state.audit"
        " && document.body.innerText.indexOf('$8,200') >= 0)",
    )
    second_raw = page.evaluate(
        "JSON.stringify({"
        " exposure: window.FreightDocDemo.state.audit.summary.risk_exposure_usd,"
        " findings: document.querySelectorAll('.finding-card').length,"
        " verdict: window.FreightDocDemo.state.audit.summary.verdict"
        "})"
    )
    second = json.loads(str(second_raw))
    checks.check(
        second["exposure"] == 8200 and second["findings"] == 5 and second["verdict"] == "HOLD",
        "second bundle switches to HOLD with $8,200 and 5 findings",
        str(second),
    )

    page.evaluate(
        "(function () {"
        " var payload = {id: 'pilot-test', title: 'Pilot test bundle', documents: ["
        "   {id: 'bol', label: 'Bill of Lading', fields: {shipper: {raw: 'A'}, consignee: {raw: 'B'}}},"
        "   {id: 'ci', label: 'Commercial Invoice', fields: {shipper: {raw: 'A'}, consignee: {raw: 'B'}}},"
        "   {id: 'pl', label: 'Packing List', fields: {shipper: {raw: 'A'}, consignee: {raw: 'B'}}}"
        " ]};"
        " var file = new File([JSON.stringify(payload)], 'bundle.json', {type: 'application/json'});"
        " window.FreightDocDemo.upload([file]);"
        " return true;"
        "})()"
    )
    wait_for_value(page, "Boolean(window.FreightDocDemo.state.pilot && document.querySelector('.pilot-card .btn'))")
    pilot_raw = page.evaluate(
        "JSON.stringify({"
        " kind: window.FreightDocDemo.state.pilot.kind,"
        " docs: window.FreightDocDemo.state.pilot.documentCount,"
        " pilotText: document.querySelector('.pilot-card').innerText,"
        " cta: document.querySelector('.pilot-card .btn').getAttribute('href')"
        "})"
    )
    pilot = json.loads(str(pilot_raw))
    checks.check(
        pilot["kind"] == "json" and pilot["docs"] == 3 and "JSON bundle received" in pilot["pilotText"]
        and str(pilot["cta"]).startswith("mailto:yiouliu2333@gmail.com"),
        "custom JSON upload shows a local preflight and pilot email CTA",
        str(pilot),
    )
    page.evaluate("document.querySelectorAll('.bundle-tab')[0].click()")
    wait_for_value(
        page,
        "Boolean(window.FreightDocDemo.state.bundle"
        " && window.FreightDocDemo.state.bundle.id === 'ship1_electronics_la'"
        " && window.FreightDocDemo.state.audit)",
    )

    page.evaluate(
        "(function () {"
        " document.getElementById('gpsrRpName').value = 'Acme EU Compliance GmbH';"
        " document.getElementById('gpsrRpAddress').value = 'Hafenstrasse 1, 20359 Hamburg, Germany';"
        " document.getElementById('gpsrRpEmail').value = 'rp@example.eu';"
        " document.getElementById('gpsrRun').click();"
        " return true;"
        "})()"
    )
    time.sleep(0.35)
    interactive_raw = page.evaluate(
        "JSON.stringify((function () {"
        " var r = window.FreightDocDemo.gpsr();"
        " return {score: r.score, status: r.status,"
        "   hasRpGap: r.findings.some(function (f) { return f.code === 'GPSR-RP-MISSING'; })};"
        "})())"
    )
    interactive = json.loads(str(interactive_raw))
    checks.check(
        interactive["score"] > 16 and interactive["status"] == "CONDITIONAL" and not interactive["hasRpGap"],
        "editing the responsible person reruns the GPSR check client-side",
        str(interactive),
    )
    page.evaluate("document.getElementById('gpsrSample').click()")
    time.sleep(0.25)

    console_errors, page_errors = page.error_report()
    checks.check(not console_errors and not page_errors, "freightdoc console.error = 0 and pageerror = 0", " | ".join(console_errors + page_errors))

    page.set_viewport(390, 844, True)
    page.navigate(base_url + "freightdoc/")
    wait_for_value(page, "Boolean(window.FreightDocDemo && window.FreightDocDemo.isReady())")
    mobile_raw = page.evaluate(
        "JSON.stringify({"
        " findings: document.querySelectorAll('.finding-card').length,"
        " samplesLoaded: window.FreightDocDemo.state.samplesLoaded,"
        " imagesOk: Array.prototype.every.call(document.images, function (img) { return img.complete && img.naturalWidth > 0; }),"
        " scrollWidth: document.documentElement.scrollWidth,"
        " innerWidth: window.innerWidth"
        "})"
    )
    mobile = json.loads(str(mobile_raw))
    checks.check(mobile["findings"] == 5, "freightdoc mobile keeps all 5 findings", str(mobile["findings"]))
    checks.check(mobile["samplesLoaded"] == 6 and mobile["imagesOk"], "freightdoc mobile loads all sample images", str(mobile["samplesLoaded"]))
    checks.check(
        mobile["scrollWidth"] <= mobile["innerWidth"] + 1,
        f"freightdoc mobile has no horizontal overflow ({mobile['scrollWidth']} <= {mobile['innerWidth']})",
    )
    console_errors, page_errors = page.error_report()
    checks.check(not console_errors and not page_errors, "freightdoc mobile console.error = 0 and pageerror = 0", " | ".join(console_errors + page_errors))


def take_screenshots(checks: Checks, page: ChromePage, base_url: str) -> None:
    checks.section("Screenshots")
    VERIFY_DIR.mkdir(parents=True, exist_ok=True)
    shots = [
        ("desktop-en-1440.png", 1440, 900, "?lang=en", False, True),
        ("desktop-zh-1440.png", 1440, 900, "?lang=zh", False, True),
        ("mobile-en-390.png", 390, 844, "?lang=en", True, True),
        ("mobile-zh-390.png", 390, 844, "?lang=zh", True, True),
        ("studio-en-1440.png", 1440, 900, "studio/?lang=en", False, True),
        ("studio-zh-1440.png", 1440, 900, "studio/?lang=zh", False, True),
        ("freightdoc-desktop-1440.png", 1440, 900, "freightdoc/", False, True),
        ("freightdoc-mobile-390.png", 390, 844, "freightdoc/", True, True),
    ]
    for filename, width, height, path, mobile, check_size in shots:
        output = VERIFY_DIR / filename
        page.set_viewport(width, height, mobile)
        page.navigate(base_url + path)
        if path.startswith("freightdoc/"):
            wait_for_value(page, "Boolean(window.FreightDocDemo && window.FreightDocDemo.isReady())")
        state = page_state(page)
        expected_lang = "zh-CN" if "lang=zh" in path else "en"
        checks.check(state["lang"] == expected_lang, f"{filename} renders in {expected_lang}", str(state["lang"]))
        if check_size:
            checks.check(state["scrollWidth"] <= width + 1, f"{filename} has no horizontal overflow ({state['scrollWidth']} <= {width})")
        page.screenshot(output)
        try:
            actual = png_size(output)
        except (ValueError, FileNotFoundError) as error:
            checks.check(False, f"{filename} rendered", str(error))
            continue
        checks.check(actual == (width, height), f"{filename} is {width}x{height} (found {actual[0]}x{actual[1]})")

    for filename, width, height, path, mobile in (
        ("desktop-en-full.png", 1440, 900, "?lang=en", False),
        ("desktop-zh-full.png", 1440, 900, "?lang=zh", False),
        ("mobile-en-full.png", 390, 844, "?lang=en", True),
        ("mobile-zh-full.png", 390, 844, "?lang=zh", True),
    ):
        output = VERIFY_DIR / filename
        page.set_viewport(width, height, mobile)
        page.navigate(base_url + path)
        page.full_page_screenshot(output, width)
        try:
            actual = png_size(output)
        except (ValueError, FileNotFoundError) as error:
            checks.check(False, f"{filename} rendered", str(error))
            continue
        checks.check(actual[0] == width and actual[1] >= height, f"{filename} is a full-page capture at width {width} (found {actual[0]}x{actual[1]})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify 2thetalab.com.")
    parser.add_argument("--no-screenshots", action="store_true", help="skip Chrome rendering and screenshots")
    args = parser.parse_args()

    checks = Checks()
    print("2θ Lab · 2ThetaLab — verification")
    print(f"Root: {ROOT}")
    check_static(checks)

    if not args.no_screenshots:
        if not CHROME.exists():
            checks.section("Screenshots")
            checks.check(False, f"Chrome found at {CHROME}")
        else:
            class QuietHandler(http.server.SimpleHTTPRequestHandler):
                def __init__(self, *handler_args: object, **handler_kwargs: object) -> None:
                    super().__init__(*handler_args, directory=str(ROOT), **handler_kwargs)

                def log_message(self, format: str, *arguments: object) -> None:
                    pass

            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base_url = f"http://127.0.0.1:{server.server_address[1]}/"
            try:
                with tempfile.TemporaryDirectory(prefix="2thetalab-verify-") as temp:
                    page = ChromePage(Path(temp) / "chrome-profile")
                    try:
                        check_runtime(checks, page, base_url)
                        check_studio_runtime(checks, page, base_url)
                        check_freightdoc_runtime(checks, page, base_url)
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
            "mobile-zh-390.png",
            "studio-en-1440.png",
            "studio-zh-1440.png",
            "freightdoc-desktop-1440.png",
            "freightdoc-mobile-390.png",
            "desktop-en-full.png",
            "desktop-zh-full.png",
            "mobile-en-full.png",
            "mobile-zh-full.png",
        ):
            print(f"  {VERIFY_DIR / name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
