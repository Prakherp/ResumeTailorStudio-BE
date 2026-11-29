from __future__ import annotations

import asyncio
import html
import os
import re
from pathlib import Path
from typing import Optional

import fitz
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.async_api import Browser, async_playwright

from .models import PdfMetrics, ResumeData

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"

A4_WIDTH_PT = 595.28
A4_HEIGHT_PT = 841.89
TOP_MARGIN_PT = 10.0
BOTTOM_MARGIN_PT = 18.0
USABLE_HEIGHT_PT = A4_HEIGHT_PT - TOP_MARGIN_PT - BOTTOM_MARGIN_PT
LINE_HEIGHT_PT = 10.0

_BOLD_PATTERN = re.compile(r"\*\*(.+?)\*\*")

_jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def format_rich_text(value: str) -> str:
    """Escape HTML safely, then convert **bold** markers to <strong>."""
    escaped = html.escape(value or "", quote=False)
    return _BOLD_PATTERN.sub(r"<strong>\1</strong>", escaped)


def render_resume_html(resume: ResumeData, show_page_guide: bool = False) -> str:
    template = _jinja_env.get_template("resume.html")
    return template.render(
        resume=resume,
        show_page_guide=show_page_guide,
        format_rich_text=format_rich_text,
    )


class PdfRendererService:
    """Manages a persistent headless Chromium instance for fast PDF generation."""

    def __init__(self) -> None:
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._lock = asyncio.Lock()

    async def startup(self) -> None:
        async with self._lock:
            if self._browser is not None:
                return
            self._playwright = await async_playwright().start()
            channel = os.getenv("PLAYWRIGHT_CHANNEL")
            launch_kwargs = {
                "headless": True,
                "args": ["--no-sandbox", "--disable-gpu"],
                "timeout": 15000,
            }
            if channel:
                self._browser = await self._playwright.chromium.launch(
                    channel=channel, **launch_kwargs
                )
            else:
                try:
                    self._browser = await self._playwright.chromium.launch(**launch_kwargs)
                except Exception:
                    self._browser = await self._playwright.chromium.launch(
                        channel="chrome", **launch_kwargs
                    )

    async def shutdown(self) -> None:
        async with self._lock:
            if self._browser is not None:
                await self._browser.close()
                self._browser = None
            if self._playwright is not None:
                await self._playwright.stop()
                self._playwright = None

    async def render_pdf(self, resume: ResumeData) -> tuple[bytes, PdfMetrics]:
        if self._browser is None:
            await self.startup()
        assert self._browser is not None

        html_content = render_resume_html(resume, show_page_guide=False)
        page = await self._browser.new_page()
        try:
            await page.set_content(html_content, wait_until="load")
            pdf_bytes = await page.pdf(
                format="A4",
                print_background=True,
                prefer_css_page_size=True,
            )
        finally:
            await page.close()

        metrics = inspect_pdf_bytes(pdf_bytes)
        return pdf_bytes, metrics


def inspect_pdf_bytes(pdf_bytes: bytes) -> PdfMetrics:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        page_count = len(doc)
        first_page = doc[0]
        page_width = float(first_page.rect.width)
        page_height = float(first_page.rect.height)

        def _page_bottom(p: fitz.Page) -> float:
            bottom = TOP_MARGIN_PT
            for block in p.get_text("dict").get("blocks", []):
                if block.get("type") == 0 and block.get("bbox"):
                    bottom = max(bottom, float(block["bbox"][3]))
            return bottom

        content_bottom_p1 = _page_bottom(first_page)
        max_y = page_height - BOTTOM_MARGIN_PT

        if page_count == 1:
            used_height = max(0.0, content_bottom_p1 - TOP_MARGIN_PT)
            remaining_pt = max(0.0, max_y - content_bottom_p1)
            overflow_pt = max(0.0, content_bottom_p1 - max_y)
        else:
            last_page = doc[-1]
            last_bottom = _page_bottom(last_page)
            extra_pages_height = (page_count - 2) * USABLE_HEIGHT_PT + max(0.0, last_bottom - TOP_MARGIN_PT)
            overflow_pt = max(LINE_HEIGHT_PT, extra_pages_height)
            used_height = USABLE_HEIGHT_PT + overflow_pt
            remaining_pt = 0.0

        fill_percentage = round((used_height / USABLE_HEIGHT_PT) * 100.0, 1)
        remaining_lines = round(remaining_pt / LINE_HEIGHT_PT, 1)

        ats_chunks = []
        links_found = []
        for page in doc:
            ats_chunks.append(page.get_text("text").strip())
            for link in page.get_links():
                uri = link.get("uri")
                if uri and uri not in links_found:
                    links_found.append(uri)

        return PdfMetrics(
            page_count=page_count,
            fits_one_page=(page_count == 1),
            page_width_pt=round(page_width, 2),
            page_height_pt=round(page_height, 2),
            content_bottom_pt=round(content_bottom_p1, 2),
            usable_height_pt=round(USABLE_HEIGHT_PT, 2),
            fill_percentage=fill_percentage,
            remaining_pt=round(remaining_pt, 1),
            remaining_lines_approx=remaining_lines,
            overflow_pt=round(overflow_pt, 1),
            links_found=links_found,
            ats_text="\n".join(ats_chunks).strip(),
        )
    finally:
        doc.close()


pdf_renderer = PdfRendererService()

