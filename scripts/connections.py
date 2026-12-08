"""Render Connections notes inside the course site's existing HTML theme."""

from datetime import date
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from bs4 import BeautifulSoup


SITE_URL = "https://gregconradismith.github.io/apsc453-science-and-authority-blog"
SITE_TITLE = "APSC 453 Science & Authority"
INDEX_ROUTE = "/connections/"
FIELDS = (
    "slug", "title", "date", "source", "summary", "author", "publication",
    "published", "source_title", "source_url",
)


def _date(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"Connections dates must use YYYY-MM-DD: {value!r}")
    return date.fromisoformat(value)


def _display_date(value):
    day = _date(value)
    return f"{day:%B} {day.day}, {day.year}"


def _page(shell, route, title, body, description):
    """Keep the theme and layout, replacing the inherited page's identity."""
    page = BeautifulSoup(shell, "lxml")
    page.title.string = f"{title} | {SITE_TITLE}"
    for link in page.select('link[rel="canonical"], link[rel="prev"], link[rel="next"]'):
        link.decompose()
    page.head.append(page.new_tag("link", rel="canonical", href=SITE_URL + route))

    for meta in page.select("meta[name], meta[property]"):
        name = meta.get("name", meta.get("property", ""))
        if name in {"og:title", "twitter:title"}:
            meta["content"] = title
        elif name in {"og:url", "twitter:url"}:
            meta["content"] = SITE_URL + route
        elif name in {"description", "og:description", "twitter:description"}:
            meta["content"] = description

    page.body["class"] = [
        value for value in page.body.get("class", [])
        if not re.fullmatch(r"(?:page-id|postid|post)-\d+", value)
    ]
    for node in page.select("#site-navigation [class]"):
        node["class"] = [
            value for value in node.get("class", [])
            if not value.startswith(("current-menu", "current_page", "current-page"))
        ]
    for node in page.select("#site-navigation [aria-current]"):
        del node["aria-current"]

    main = page.select_one("#main")
    if main is None:
        raise ValueError("The Resources HTML shell must contain #main")
    main.clear()
    article = BeautifulSoup(
        '<article class="page type-page status-publish hentry">'
        '<header class="entry-header">'
        f'<h1 class="entry-title">{escape(title)}</h1></header>'
        f'<div class="entry-content">{body}</div></article>',
        "html.parser",
    ).article
    main.append(article)
    return {"title": title, "type": "page", "html": str(page)}


def render_connections(root, manifest):
    """Return full HTML pages for the index and every registered note.

    The legacy manifest is read-only. Connections metadata and body fragments
    live in content/connections; @@BASE@@ links remain for build.py to resolve.
    """
    root = Path(root)
    directory = (root / "content" / "connections").resolve()
    entries = json.loads((directory / "index.json").read_text(encoding="utf8"))
    if not isinstance(entries, list):
        raise ValueError("Connections index.json must contain a list of notes")
    if INDEX_ROUTE in manifest:
        raise ValueError(f"Connections route already exists in the manifest: {INDEX_ROUTE}")

    slugs = set()
    notes = []
    for entry in entries:
        if not isinstance(entry, dict) or any(
            not isinstance(entry.get(field), str) or not entry[field].strip()
            for field in FIELDS
        ):
            raise ValueError(f"Every Connections note needs nonempty text fields: {FIELDS}")
        slug = entry["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid Connections slug: {slug!r}")
        route = f"{INDEX_ROUTE}{slug}/"
        if slug in slugs or route in manifest:
            raise ValueError(f"Duplicate Connections route: {route}")
        slugs.add(slug)
        _date(entry["date"])
        _date(entry["published"])

        source = Path(entry["source"])
        resolved = (directory / source).resolve()
        if (
            source.is_absolute() or ".." in source.parts
            or source.suffix.lower() != ".html"
            or not resolved.is_relative_to(directory)
        ):
            raise ValueError(f"Unsafe Connections source path: {entry['source']!r}")
        url = urlsplit(entry["source_url"])
        if url.scheme not in {"https", "http"} or not url.netloc:
            raise ValueError(f"Connections source_url must be an HTTP(S) URL: {entry['source_url']!r}")
        notes.append((entry, route, resolved.read_text(encoding="utf8")))

    notes.sort(key=lambda note: (note[0]["date"], note[0]["slug"]), reverse=True)
    shell = (root / "content" / "resources.html").read_text(encoding="utf8")
    introduction = (
        "New readings and other material connected to scientific expertise, "
        "institutional authority, and public trust. Each note links to its "
        "source and suggests where the material fits in the course."
    )
    index_body = [f"<p>{introduction}</p>"]
    pages = {}
    for entry, route, fragment in notes:
        text = {key: escape(value) for key, value in entry.items() if isinstance(value, str)}
        published = _display_date(entry["published"])
        added = _display_date(entry["date"])
        citation = (
            f'{text["author"]}, <em>{text["publication"]}</em>, '
            f'<time datetime="{text["published"]}">{published}</time>'
        )
        note_href = "@@BASE@@" + route.lstrip("/")
        index_body.append(
            '<section class="connection-summary">'
            f'<h2><a href="{note_href}">{text["title"]}</a></h2>'
            f'<p>{citation}</p><p>{text["summary"]}</p></section>'
        )
        body = (
            f'<p><em>Connection added <time datetime="{text["date"]}">{added}</time></em></p>'
            f'<p><strong>Read:</strong> <a href="{text["source_url"]}">{text["source_title"]}</a>, '
            f'{citation}.</p>'
            f'{fragment}\n'
            '<p><a href="@@BASE@@connections/">Back to Connections</a></p>'
        )
        pages[route] = _page(shell, route, entry["title"], body, entry["summary"])

    if not notes:
        index_body.append("<p>New connections will be collected here as they are added.</p>")
    index = _page(shell, INDEX_ROUTE, "Connections", "\n".join(index_body), introduction)
    return {INDEX_ROUTE: index, **pages}
