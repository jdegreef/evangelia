"""A presentation's slides: parsed from its Markdown, and written as PowerPoint.

Markdown shape (see Presentation):

    ## First slide title
    Some text.
    - A point
    Notes:
    What to say here.
    ---
    ## Second slide
"""

import io
import re

from pptx import Presentation as PptxDeck
from pptx.dml.color import RGBColor
from pptx.util import Pt

SEPARATOR = re.compile(r"^\s*---\s*$", re.MULTILINE)
NOTES = re.compile(r"^\s*(?:Notes|Notas):\s*$", re.MULTILINE | re.IGNORECASE)

INK = RGBColor(0x1F, 0x24, 0x30)
ACCENT = RGBColor(0x9A, 0x3B, 0x26)


def parse(markdown: str) -> list[dict]:
    """[{title, body, notes}] in order; body and notes stay Markdown."""
    slides = []
    for chunk in SEPARATOR.split(markdown.replace("\r\n", "\n")):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = NOTES.split(chunk, maxsplit=1)
        content, notes = parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")
        lines = content.split("\n")
        title = ""
        if lines and lines[0].startswith("#"):
            title = lines.pop(0).lstrip("#").strip()
        slides.append(
            {"title": title, "body": "\n".join(lines).strip(), "notes": notes}
        )
    return slides


INLINE = re.compile(r"(\*\*|__|\*|_|`)")


def _plain(text: str) -> str:
    """Markdown inline marks and links dropped, for a slide's text."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return INLINE.sub("", text).strip()


def _lines(body: str) -> list[tuple[int, str]]:
    """(indent level, text) for each non-empty line; bullets become level 0 or 1."""
    out = []
    for raw in body.split("\n"):
        if not raw.strip():
            continue
        m = re.match(r"^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$", raw)
        if m:
            out.append((1 if len(m[1]) >= 2 else 0, _plain(m[2])))
        else:
            out.append((0, _plain(raw.lstrip("> "))))
    return out


def to_pptx(title: str, slides: list[dict], credit: str) -> bytes:
    """A PowerPoint file: a title slide, then one slide per parsed slide."""
    deck = PptxDeck()
    title_layout, content_layout = deck.slide_layouts[0], deck.slide_layouts[1]

    cover = deck.slides.add_slide(title_layout)
    cover.shapes.title.text = title
    cover.placeholders[1].text = "evangelia.life"

    for item in slides:
        slide = deck.slides.add_slide(content_layout)
        slide.shapes.title.text = item["title"]
        for run in slide.shapes.title.text_frame.paragraphs[0].runs:
            run.font.color.rgb = ACCENT
        frame = slide.placeholders[1].text_frame
        frame.clear()
        for i, (level, text) in enumerate(_lines(item["body"])):
            paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            paragraph.text = text
            paragraph.level = level
            for run in paragraph.runs:
                run.font.size = Pt(26 if level == 0 else 22)
                run.font.color.rgb = INK
        if item["notes"]:
            slide.notes_slide.notes_text_frame.text = item["notes"]

    end = deck.slides.add_slide(deck.slide_layouts[5])
    end.shapes.title.text = credit

    out = io.BytesIO()
    deck.save(out)
    return out.getvalue()
