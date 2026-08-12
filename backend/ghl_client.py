import os
import re
import time
import requests
from dotenv import load_dotenv

load_dotenv()

GHL_API_BASE = "https://services.leadconnectorhq.com"
GHL_API_VERSION = "2021-07-28"

GHL_API_KEY = os.environ.get("GHL_API_KEY")
GHL_LOCATION_ID = os.environ.get("GHL_LOCATION_ID")
GHL_BLOG_ID = os.environ.get("GHL_BLOG_ID")
GHL_BLOG_AUTHOR_ID = os.environ.get("GHL_BLOG_AUTHOR_ID")
GHL_BLOG_CATEGORY_ID = os.environ.get("GHL_BLOG_CATEGORY_ID")


class GHLError(Exception):
    """Raised when a GoHighLevel API call fails, or the integration isn't configured."""


def _headers():
    if not GHL_API_KEY:
        raise GHLError("GHL_API_KEY is not configured in backend/.env")
    return {
        "Authorization": f"Bearer {GHL_API_KEY}",
        "Version": GHL_API_VERSION,
        "Accept": "application/json",
        "Content-Type": "application/json",
    }


def _require_config():
    missing = [name for name, val in [
        ("GHL_API_KEY", GHL_API_KEY),
        ("GHL_LOCATION_ID", GHL_LOCATION_ID),
        ("GHL_BLOG_ID", GHL_BLOG_ID),
    ] if not val]
    if missing:
        raise GHLError(f"Missing required GHL config in backend/.env: {', '.join(missing)}")


def _slugify(text: str, max_len: int = 80) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    if len(slug) > max_len:
        # Cut at the last word boundary within the limit instead of mid-word
        # (e.g. "...edmonton-posts" should not become "...edmonton-po").
        truncated = slug[:max_len]
        last_hyphen = truncated.rfind("-")
        slug = truncated[:last_hyphen] if last_hyphen > 0 else truncated
    return slug or f"post-{int(time.time())}"


def _extract_title(full_html: str) -> str:
    """Pulls the plain-text headline out of the rendered report's <div class="h1">,
    stripping the inner <span class="accent"> wrapper and any other tags."""
    match = re.search(r'<div class="h1">(.*?)</div>', full_html, re.DOTALL)
    if not match:
        return "Triton Capital Market Intelligence Report"
    text = re.sub(r"<[^>]+>", "", match.group(1))
    text = re.sub(r"\s+", " ", text).strip()
    return text or "Triton Capital Market Intelligence Report"


def _extract_body_for_ghl(full_html: str) -> str:
    """The generated report is a full standalone HTML document (its own <style>
    block, <html>/<head>/<body> wrapper). GHL's blog 'rawHTML' field is the
    CONTENT dropped inside GHL's own blog theme/template, not a full competing
    document - nesting <html>/<head>/<body> in there would be invalid and likely
    render broken. This extracts just the <style> block (our CSS is scoped to
    distinctively-named classes like .doc/.kpi/.part-wrap, unlikely to collide
    with GHL's own theme) plus the <body> contents, dropping the outer document
    wrapper - preserving the exact Triton branding/layout inside the post
    instead of falling back to GHL's default blog theme styling.
    """
    style_match = re.search(r"<style>.*?</style>", full_html, re.DOTALL)
    body_match = re.search(r"<body>(.*?)</body>", full_html, re.DOTALL)
    style_block = style_match.group(0) if style_match else ""
    body_block = body_match.group(1) if body_match else full_html
    return style_block + "\n" + body_block


def create_blog_draft(full_html: str) -> dict:
    """Creates a DRAFT post in the configured GHL blog from a fully-rendered
    blog.html report. Returns the created post's data (includes '_id', 'title',
    'status', 'urlSlug')."""
    _require_config()

    title = _extract_title(full_html)
    body = _extract_body_for_ghl(full_html)
    slug = _slugify(title)

    payload = {
        "locationId": GHL_LOCATION_ID,
        "blogId": GHL_BLOG_ID,
        "title": title,
        "urlSlug": slug,
        "status": "DRAFT",
        "rawHTML": body,
        "description": title,
    }
    if GHL_BLOG_AUTHOR_ID:
        payload["author"] = GHL_BLOG_AUTHOR_ID
    if GHL_BLOG_CATEGORY_ID:
        payload["categories"] = [GHL_BLOG_CATEGORY_ID]

    resp = requests.post(f"{GHL_API_BASE}/blogs/posts", headers=_headers(), json=payload, timeout=30)
    if resp.status_code not in (200, 201):
        raise GHLError(f"GHL create blog post failed ({resp.status_code}): {resp.text[:500]}")

    data = resp.json()
    return data.get("blogPost") or data
