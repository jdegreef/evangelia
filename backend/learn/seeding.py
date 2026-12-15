"""Starter content: the first course, reading plans and a presentation.

The files in learn/seed/ (TOML, one per piece and language) are loaded once by
migration 0002 as **drafts**, for an editor to read and publish in the admin.
A piece whose (slug, language) already exists is left alone, so loading again
never overwrites an editor's changes: `manage.py load_learning_seed`.

`get_model` is `apps.get_model`, from a migration or from django.apps.
"""

import tomllib
from pathlib import Path

from django.utils import timezone

SEED = Path(__file__).resolve().parent / "seed"
MODELS = {"course": "Course", "plan": "ReadingPlan", "presentation": "Presentation"}
COMMON = ["slug", "language", "title", "summary", "body", "passages"]


def load(get_model, publish: bool = False) -> list[str]:
    """Create the seed pieces that don't exist yet; returns "kind slug (language)" for each."""
    made = []
    for path in sorted(SEED.glob("*.toml")):
        with path.open("rb") as fh:
            data = tomllib.load(fh)
        kind = data["kind"]
        model = get_model("learn", MODELS[kind])
        if model.objects.filter(slug=data["slug"], language=data["language"]).exists():
            continue
        fields = {k: data[k] for k in COMMON if k in data}
        fields["body"] = fields.get("body", "").strip()
        if kind == "course":
            fields["level"] = data.get("level", "beginner")
        elif kind in ("plan", "presentation"):
            fields["audience"] = data.get("audience", "")
        if publish:
            fields.update(status="published", published_at=timezone.now())
        row = model.objects.create(**fields)

        if kind == "course":
            Lesson = get_model("learn", "Lesson")
            QuizQuestion = get_model("learn", "QuizQuestion")
            for i, item in enumerate(data.get("lessons", []), start=1):
                lesson = Lesson.objects.create(
                    course=row,
                    order=i,
                    slug=item["slug"],
                    title=item["title"],
                    summary=item.get("summary", ""),
                    body=item["body"].strip(),
                    minutes=item.get("minutes", 10),
                    passages=item.get("passages", []),
                    video_url=item.get("video_url", ""),
                )
                for j, q in enumerate(item.get("questions", []), start=1):
                    QuizQuestion.objects.create(
                        lesson=lesson,
                        order=j,
                        prompt=q["prompt"],
                        choices=q["choices"],
                        answer=q["answer"],
                        explanation=q.get("explanation", ""),
                    )
        elif kind == "plan":
            PlanDay = get_model("learn", "PlanDay")
            for item in data.get("days", []):
                PlanDay.objects.create(
                    plan=row,
                    day=item["day"],
                    title=item["title"],
                    passages=item.get("passages", []),
                    note=item.get("note", ""),
                )
        made.append(f"{kind} {data['slug']} ({data['language']})")
    return made
