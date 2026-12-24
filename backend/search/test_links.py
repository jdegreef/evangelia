"""Every link to the site's own pages in the bundled content goes somewhere.

The site warns about a broken link at build time but still deploys, so a
link to a page that was renamed or switched off (the prayer wall) could sit
in an answer for months. This loads every seed the way a deploy does and
checks each `](/path/)` in the seed files against the pages that exist: the
site's fixed routes and every published piece registered for search.
"""

import re
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase

from search.registry import searchables

BASE = Path(settings.BASE_DIR)
ROUTES = BASE.parent / "frontend" / "src" / "routes"
STATIC = BASE.parent / "frontend" / "static"
SEEDS = [
    "apologetics/library",
    "content/seed",
    "learn/seed",
    "share/seed",
]
LINK = re.compile(r"\]\((/[^)\s#?]*)")


def fixed_routes() -> set[str]:
    """The site's pages that take no slug: /questions/, /share/daily/…"""
    found = {"/"}
    for page in ROUTES.rglob("+page.svelte"):
        parts = page.parent.relative_to(ROUTES).parts
        if not any(p.startswith("[") for p in parts) and parts:
            found.add("/" + "/".join(parts) + "/")
    return found


class InternalLinkTests(TestCase):
    def test_every_internal_link_in_the_seeds_goes_to_a_page(self):
        for command, kwargs in [
            ("load_share_seed", {}),
            ("load_learning_seed", {"publish": True}),
            ("load_apologetics", {}),
            ("load_content_seed", {}),
            ("load_topics", {}),
        ]:
            call_command(command, stdout=StringIO(), **kwargs)
        pages = fixed_routes()
        for s in searchables():
            for language in settings.CONTENT_LANGUAGES:
                pages.update(s.path(row) for row in s.published(language))
        broken = []
        for root in SEEDS:
            for path in sorted((BASE / root).rglob("*")):
                if path.suffix not in (".md", ".toml"):
                    continue
                for target in LINK.findall(path.read_text(encoding="utf-8")):
                    # A link may carry a language prefix (/es/questions/x/).
                    bare = re.sub(r"^/[a-z]{2}(?=/)", "", target)
                    bare = bare if bare.endswith("/") else bare + "/"
                    # A picture (/maps/…svg) is a file of the site's own.
                    if (STATIC / target.lstrip("/")).is_file():
                        continue
                    if bare not in pages:
                        broken.append(f"{path.relative_to(BASE)}: {target}")
        self.assertEqual(broken, [], "Links to pages that do not exist")
