"""Which seed files still need a translation.

English is the source. Every Markdown or TOML file written in English under
the seed folders below should have a counterpart in each other language of
settings.CONTENT_LANGUAGES, under the same name. `missing()` lists the ones
that don't; `manage.py translation_status` prints them.

A new English file must arrive with its translations, or be listed in
translations_pending.txt (one `<language> <path>` per line) until they come.
The editorial test fails on anything missing that isn't listed, and on a
listed line that is no longer missing, so the list only shrinks.
Testimonies are not seed files and are not checked here.
"""

from pathlib import Path

from django.conf import settings

BASE = Path(settings.BASE_DIR)
PENDING_FILE = Path(__file__).with_name("translations_pending.txt")
SOURCE = "en"


def _folder_seeds():
    """(english path, path for a language) for folder-per-language seeds."""
    for root in (
        "apologetics/library",
        "share/seed",
        "content/seed/articles",
        "content/seed/guides",
    ):
        en_root = BASE / root / SOURCE
        for path in sorted(en_root.rglob("*.md")):
            rel = path.relative_to(en_root)
            yield path, lambda lang, root=root, rel=rel: BASE / root / lang / rel


def _suffix_seeds():
    """(english path, path for a language) for `<slug>.<lang>.toml` seeds."""
    for path in sorted((BASE / "learn/seed").glob(f"*.{SOURCE}.toml")):
        slug = path.name[: -len(f".{SOURCE}.toml")]
        yield (
            path,
            lambda lang, path=path, slug=slug: path.with_name(f"{slug}.{lang}.toml"),
        )


def missing() -> list[tuple[str, str]]:
    """[(language, path relative to backend/)] for every translation not written yet."""
    out = []
    for _, counterpart in [*_folder_seeds(), *_suffix_seeds()]:
        for lang in settings.CONTENT_LANGUAGES:
            if lang == SOURCE:
                continue
            target = counterpart(lang)
            if not target.exists():
                out.append((lang, str(target.relative_to(BASE))))
    return out


def pending() -> set[tuple[str, str]]:
    """The translations listed in translations_pending.txt as still to do."""
    if not PENDING_FILE.exists():
        return set()
    lines = PENDING_FILE.read_text(encoding="utf-8").splitlines()
    out = set()
    for line in lines:
        line = line.split("#", 1)[0].strip()
        if line:
            lang, path = line.split(maxsplit=1)
            out.add((lang, path))
    return out
