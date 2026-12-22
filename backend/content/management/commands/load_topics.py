"""Load the topics in content/seed/topics.toml and tag pieces with them.

Missing topics and translations are created; existing ones are never
touched. A piece (question, article, guide, course, plan or presentation, in
any language) is tagged only while it has no topics at all, so tags an editor
changes in the admin survive every deploy.

    uv run python manage.py load_topics
"""

import tomllib
from collections import defaultdict
from pathlib import Path

from django.core.management.base import BaseCommand

from apologetics.models import Question
from learn.models import Course, Presentation, ReadingPlan

from ...models import Article, Guide, Topic, TopicTranslation

SEED = Path(__file__).resolve().parents[2] / "seed" / "topics.toml"
KINDS = {
    "questions": Question,
    "articles": Article,
    "guides": Guide,
    "courses": Course,
    "plans": ReadingPlan,
    "presentations": Presentation,
}


def read(path: Path = SEED) -> list[dict]:
    with path.open("rb") as f:
        return tomllib.load(f)["topic"]


class Command(BaseCommand):
    help = "Create the topics in content/seed/topics.toml and tag untagged pieces."

    def handle(self, *args, **options):
        topics = read()
        made = translated = tagged = 0
        wanted = {kind: defaultdict(list) for kind in KINDS}
        for spec in topics:
            topic, created = Topic.objects.get_or_create(
                slug=spec["slug"], defaults={"order": spec.get("order", 0)}
            )
            made += created
            for language, (name, question, *rest) in spec["names"].items():
                _, created = TopicTranslation.objects.get_or_create(
                    topic=topic,
                    language=language,
                    defaults={
                        "name": name,
                        "question": question,
                        "summary": rest[0] if rest else "",
                    },
                )
                translated += created
            for kind in KINDS:
                for slug in spec.get(kind, []):
                    wanted[kind][slug].append(topic)
        for kind, model in KINDS.items():
            slugs = wanted[kind]
            rows = model.objects.filter(slug__in=slugs).prefetch_related("topics")
            for row in rows:
                if not row.topics.all():
                    row.topics.set(slugs[row.slug])
                    tagged += 1
        self.stdout.write(
            f"Topics: {made} created, {translated} translations added, {tagged} pieces tagged."
        )
