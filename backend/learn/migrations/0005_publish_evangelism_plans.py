"""Publish the evangelism reading plans (James asked for them published, 2026-12-16).

On an existing database the release command creates these already published;
this covers a fresh database, where migration 0002 loads every seed file as a
draft. Only rows still in draft are touched.
"""

from django.db import migrations
from django.utils import timezone

BATCH = {
    "ReadingPlan": [
        "evangelism-in-acts",
        "30-day-sharing-challenge",
        "praying-for-friends",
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
    dependencies = [("learn", "0004_publish_second_batch")]

    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
