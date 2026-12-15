"""Read the seed resources under share/seed/<language>/<slug>.md.

A seed file is front matter, an optional intro, sections and an optional
closing:

    ---
    kind: presentation
    title: The Romans Road
    summary: One sentence.
    share_text: The WhatsApp message.
    card_ref: ROM.6.23
    order: 1
    ---
    Intro in Markdown.

    ## First section heading
    refs: ROM.3.23, ROM.3.10-12
    Body in Markdown.

    ## Closing
    Closing in Markdown (a section headed exactly "Closing" is the closing).

The slug is the file name and the language the folder.
"""

from dataclasses import dataclass, field
from pathlib import Path

SEED_DIR = Path(__file__).resolve().parent / "seed"
CLOSING = "Closing"


@dataclass
class SeedSection:
    heading: str
    body: str
    refs: list[str] = field(default_factory=list)


@dataclass
class Seed:
    slug: str
    language: str
    kind: str
    title: str
    summary: str = ""
    share_text: str = ""
    card_ref: str = ""
    order: int = 0
    intro: str = ""
    closing: str = ""
    sections: list[SeedSection] = field(default_factory=list)


def parse(text: str, slug: str, language: str) -> Seed:
    if not text.startswith("---\n"):
        raise ValueError(f"{language}/{slug}: no front matter")
    head, _, rest = text[4:].partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    seed = Seed(
        slug=slug,
        language=language,
        kind=meta["kind"],
        title=meta["title"],
        summary=meta.get("summary", ""),
        share_text=meta.get("share_text", ""),
        card_ref=meta.get("card_ref", ""),
        order=int(meta.get("order", 0)),
    )
    chunks = ("\n" + rest).split("\n## ")
    seed.intro = chunks[0].strip()
    for chunk in chunks[1:]:
        heading, _, body = chunk.partition("\n")
        body = body.strip()
        refs = []
        if body.startswith("refs:"):
            line, _, body = body.partition("\n")
            refs = [r.strip() for r in line[len("refs:") :].split(",") if r.strip()]
        if heading.strip() == CLOSING:
            seed.closing = body.strip()
        else:
            seed.sections.append(SeedSection(heading.strip(), body.strip(), refs))
    return seed


def load_all(seed_dir: Path = SEED_DIR) -> list[Seed]:
    return [
        parse(path.read_text(encoding="utf-8"), path.stem, path.parent.name)
        for path in sorted(seed_dir.glob("*/*.md"))
    ]
