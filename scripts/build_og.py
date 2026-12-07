#!/usr/bin/env python3
"""Render the 1200x630 Open Graph card with headless Chrome."""

from __future__ import annotations

import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "og-card.png"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

CARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page { size: 1200px 630px; margin: 0; }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; width: 1200px; height: 630px; }
  body {
    background: #F7F4EC;
    color: #16181D;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
    position: relative;
  }
  .frame {
    position: absolute;
    inset: 30px;
    border: 1px solid #E2DACB;
  }
  .vrule {
    position: absolute;
    top: 30px;
    bottom: 30px;
    left: 792px;
    width: 1px;
    background: #E2DACB;
  }
  .top {
    position: absolute;
    top: 58px;
    left: 64px;
    right: 64px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 21px;
    font-weight: 600;
    letter-spacing: -0.02em;
  }
  .brand svg { width: 36px; height: 36px; }
  .top-meta, .footer-meta, .domain, .eyebrow, .tags {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
    text-transform: uppercase;
  }
  .top-meta {
    font-size: 11px;
    letter-spacing: 0.13em;
    color: #7A808B;
  }
  .main {
    position: absolute;
    left: 64px;
    top: 186px;
    width: 690px;
  }
  .eyebrow {
    display: flex;
    align-items: center;
    gap: 11px;
    margin: 0 0 22px;
    color: #C24124;
    font-size: 12px;
    letter-spacing: 0.14em;
  }
  .eyebrow i {
    display: block;
    width: 8px;
    height: 8px;
    background: #C24124;
  }
  h1 {
    margin: 0;
    font-family: "Iowan Old Style", "New York", Georgia, "Songti SC", serif;
    font-size: 78px;
    font-weight: 500;
    line-height: 1.02;
    letter-spacing: -0.035em;
    white-space: nowrap;
  }
  .role {
    margin: 26px 0 0;
    color: #545B66;
    font-size: 23px;
    line-height: 1.45;
    letter-spacing: -0.01em;
  }
  .tags {
    display: flex;
    gap: 8px;
    margin-top: 30px;
    font-size: 10px;
    letter-spacing: 0.09em;
    color: #545B66;
  }
  .tags span {
    padding: 6px 9px;
    border: 1px solid #E2DACB;
    background: #FFFFFF;
  }
  .footer {
    position: absolute;
    left: 64px;
    right: 64px;
    bottom: 58px;
    padding-top: 16px;
    border-top: 1px solid #16181D;
    display: flex;
    align-items: baseline;
    justify-content: space-between;
  }
  .domain {
    font-size: 17px;
    letter-spacing: 0.03em;
    color: #16181D;
  }
  .footer-meta {
    font-size: 10px;
    letter-spacing: 0.13em;
    color: #7A808B;
  }
  .mark-large {
    position: absolute;
    left: 858px;
    top: 148px;
    width: 286px;
    height: 286px;
  }
  .mark-caption {
    position: absolute;
    left: 864px;
    top: 466px;
    width: 274px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
    text-transform: uppercase;
    font-size: 9px;
    letter-spacing: 0.14em;
    color: #7A808B;
    display: flex;
    justify-content: space-between;
  }
  .corner {
    position: absolute;
    width: 9px;
    height: 9px;
    border: 1px solid #C24124;
  }
  .corner-a { left: 22px; top: 22px; }
  .corner-b { right: 22px; bottom: 22px; }
</style>
</head>
<body>
  <div class="frame"></div>
  <div class="vrule"></div>
  <i class="corner corner-a"></i>
  <i class="corner corner-b"></i>

  <header class="top">
    <div class="brand">
      <svg viewBox="0 0 32 32" aria-hidden="true">
        <circle cx="16" cy="16" r="9.25" fill="none" stroke="#16181D" stroke-width="1.6"/>
        <ellipse cx="16" cy="16" rx="4.4" ry="9.25" fill="none" stroke="#16181D" stroke-width="1.6"/>
        <path d="M11.6 16h8.8" fill="none" stroke="#16181D" stroke-width="1.6"/>
        <circle cx="24.5" cy="7.5" r="1.9" fill="#C24124"/>
      </svg>
      <span>2ThetaLab</span>
    </div>
    <div class="top-meta">Independent Builder / 2026</div>
  </header>

  <main class="main">
    <p class="eyebrow"><i></i>2THETALAB · YIOU</p>
    <h1>2ThetaLab · Yiou</h1>
    <p class="role">AI Agent Builder · Data APIs · Open Source</p>
    <div class="tags">
      <span>APIs</span><span>MCP</span><span>MICRO-SAAS</span><span>OPEN SOURCE</span>
    </div>
  </main>

  <svg class="mark-large" viewBox="0 0 200 200" aria-hidden="true">
    <circle cx="100" cy="100" r="76" fill="none" stroke="#16181D" stroke-width="2.2"/>
    <ellipse cx="100" cy="100" rx="35" ry="76" fill="none" stroke="#16181D" stroke-width="2.2"/>
    <path d="M65 100h70" fill="none" stroke="#16181D" stroke-width="2.2"/>
    <circle cx="158" cy="42" r="10" fill="#C24124"/>
  </svg>
  <div class="mark-caption"><span>02 / THETA</span><span>EST. 2026</span></div>

  <footer class="footer">
    <span class="domain">lyizhou.github.io</span>
    <span class="footer-meta">Tools / Open Source / Writing</span>
  </footer>
</body>
</html>
"""


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def main() -> int:
    if not CHROME.exists():
        print(f"Chrome not found: {CHROME}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="2thetalab-og-") as temp:
        temp_dir = Path(temp)
        html_path = temp_dir / "og-card.html"
        profile = temp_dir / "chrome-profile"
        html_path.write_text(CARD_HTML, encoding="utf-8")

        command = [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--user-data-dir={profile}",
            "--window-size=1200,630",
            "--virtual-time-budget=1500",
            f"--screenshot={OUT}",
            html_path.resolve().as_uri(),
        ]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            print(result.stderr.strip() or "Chrome screenshot failed", file=sys.stderr)
            return 1

    width, height = png_size(OUT)
    if (width, height) != (1200, 630):
        print(f"Unexpected OG card size: {width}x{height}", file=sys.stderr)
        return 1

    print(f"Wrote {OUT.relative_to(ROOT)} ({width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
