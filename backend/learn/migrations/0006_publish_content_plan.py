"""Publish the plans and courses from the 30-piece content plan (James asked
for them, 2026-12-17).

On an existing database the release command creates these already published;
this covers a fresh database, where migration 0002 loads every seed file as a
draft. Only rows still in draft are touched.
"""

from django.db import migrations
from django.utils import timezone

BATCH = {
    "ReadingPlan": ["bible-in-a-year", "holy-week", "peace-for-anxious-hearts"],
    "Course": [
        "is-there-a-god",
        "can-i-trust-the-bible",
        "who-is-jesus",
        "where-is-god-in-suffering",
        "christianity-and-other-religions",
        "following-jesus",
        "how-to-read-the-bible",
        "how-to-pray",
    ],
}


def publish(apps, schema_editor):
    now = timezone.now()
    for model_name, slugs in BATCH.items():
        model = apps.get_model("learn", model_name)
        model.objects.filter(slug__in=slugs, status="draft").update(
            status="published", published_at=now
        )


class Migration(migrations.Migration):
    dependencies = [("learn", "0005_publish_evangelism_plans")]

    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
