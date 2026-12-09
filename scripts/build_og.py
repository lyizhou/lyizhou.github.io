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
    color: #191C1A;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
    position: relative;
  }
  .grid {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(25, 28, 26, 0.045) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(25, 28, 26, 0.045) 1px, transparent 1px);
    background-size: 80px 80px;
    background-position: 24px 24px;
  }
  .frame {
    position: absolute;
    inset: 26px;
    border: 1px solid #DED6C7;
  }
  .corner {
    position: absolute;
    width: 9px;
    height: 9px;
    border: 1px solid #C24124;
  }
  .corner-a { left: 18px; top: 18px; }
  .corner-b { right: 18px; bottom: 18px; }
  .mono, .top-meta, .eyebrow, .tags, .panel-label, .row-status, .footer-meta, .domain {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
    text-transform: uppercase;
  }
  .top {
    position: absolute;
    top: 48px;
    left: 62px;
    right: 62px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 22px;
    font-weight: 600;
    letter-spacing: -0.02em;
  }
  .brand svg { width: 36px; height: 36px; }
  .top-meta {
    font-size: 10px;
    letter-spacing: 0.15em;
    color: #6E7470;
  }
  .main {
    position: absolute;
    left: 62px;
    top: 150px;
    width: 650px;
  }
  .eyebrow {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 0 0 16px;
    color: #C24124;
    font-size: 11px;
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
    font-size: 92px;
    font-weight: 500;
    line-height: 0.92;
    letter-spacing: -0.045em;
  }
  .role {
    max-width: 610px;
    margin: 22px 0 0;
    color: #4E5550;
    font-size: 19px;
    line-height: 1.46;
    letter-spacing: -0.005em;
  }
  .tags {
    display: flex;
    gap: 7px;
    margin-top: 22px;
    font-size: 9px;
    letter-spacing: 0.1em;
    color: #4E5550;
  }
  .tags span {
    padding: 6px 8px;
    border: 1px solid #DED6C7;
    background: #FFFDF7;
  }
  .panel {
    position: absolute;
    left: 770px;
    top: 142px;
    width: 366px;
    border-top: 1px solid #191C1A;
  }
  .panel-label {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin: 0;
    padding: 10px 0 14px;
    color: #6E7470;
    font-size: 9px;
    letter-spacing: 0.13em;
  }
  .layer-row {
    display: grid;
    grid-template-columns: 30px minmax(0, 1fr) auto;
    gap: 12px;
    align-items: center;
    padding: 13px 0;
    border-top: 1px solid #DED6C7;
  }
  .layer-id {
    color: #6E7470;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, monospace;
    font-size: 10px;
    letter-spacing: 0.08em;
  }
  .layer-name {
    font-family: "Iowan Old Style", "New York", Georgia, "Songti SC", serif;
    font-size: 16px;
    line-height: 1.2;
    letter-spacing: -0.01em;
  }
  .row-status {
    font-size: 8px;
    letter-spacing: 0.08em;
    color: #6E7470;
    white-space: nowrap;
  }
  .row-status.live {
    padding: 4px 6px;
    border: 1px solid rgba(194, 65, 36, 0.35);
    color: #C24124;
  }
  .row-status.tools {
    padding: 4px 6px;
    border: 1px solid rgba(194, 65, 36, 0.35);
    color: #C24124;
  }
  .footer {
    position: absolute;
    left: 62px;
    right: 62px;
    bottom: 42px;
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    padding-top: 15px;
    border-top: 1px solid #191C1A;
  }
  .domain {
    font-size: 18px;
    letter-spacing: 0.03em;
    color: #191C1A;
    text-transform: none;
  }
  .footer-meta {
    font-size: 9px;
    letter-spacing: 0.13em;
    color: #6E7470;
  }
</style>
</head>
<body>
  <div class="grid"></div>
  <div class="frame"></div>
  <i class="corner corner-a"></i>
  <i class="corner corner-b"></i>

  <header class="top">
    <div class="brand">
      <svg viewBox="0 0 32 32" aria-hidden="true">
        <circle cx="16" cy="16" r="9.25" fill="none" stroke="#191C1A" stroke-width="1.6"/>
        <ellipse cx="16" cy="16" rx="4.4" ry="9.25" fill="none" stroke="#191C1A" stroke-width="1.6"/>
        <path d="M11.6 16h8.8" fill="none" stroke="#191C1A" stroke-width="1.6"/>
        <circle cx="24.5" cy="7.5" r="1.9" fill="#C24124"/>
      </svg>
      <span>2θ Lab</span>
    </div>
    <div class="top-meta">2ThetaLab / Public Build</div>
  </header>

  <main class="main">
    <p class="eyebrow"><i></i>2THETALAB · PERSONAL AGENT OS</p>
    <h1>Personal<br>Agent OS</h1>
    <p class="role">A personal AI operating system built from plain text, Git, CLI, and role-scoped specialized agents.</p>
    <div class="tags">
      <span>PLAIN TEXT</span><span>GIT</span><span>CLI</span><span>ROLE-SCOPED AGENTS</span>
    </div>
  </main>

  <aside class="panel">
    <p class="panel-label"><span>System Map</span><span>05 Layers</span></p>
    <div class="layer-row">
      <span class="layer-id">L1</span>
      <span class="layer-name">Plain-Text Memory</span>
      <span class="row-status live">EP.01 Live</span>
    </div>
    <div class="layer-row">
      <span class="layer-id">L2</span>
      <span class="layer-name">Signal Bus</span>
      <span class="row-status">EP.02 Next</span>
    </div>
    <div class="layer-row">
      <span class="layer-id">L3</span>
      <span class="layer-name">Agent Orchestration</span>
      <span class="row-status">Drafting</span>
    </div>
    <div class="layer-row">
      <span class="layer-id">L4</span>
      <span class="layer-name">Engineering QA</span>
      <span class="row-status">Drafting</span>
    </div>
    <div class="layer-row">
      <span class="layer-id">L5</span>
      <span class="layer-name">Shipped Artifacts</span>
      <span class="row-status tools">6 Tools</span>
    </div>
  </aside>

  <footer class="footer">
    <span class="domain">2thetalab.com</span>
    <span class="footer-meta">Plain Text / Git / CLI</span>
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
