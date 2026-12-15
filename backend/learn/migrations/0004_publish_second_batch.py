"""Publish the second batch of seed content (James approved all content, 2026-12-15).

On an existing database the release command creates these already published;
this covers a fresh database, where migration 0002 loads every seed file as a
draft. Only rows still in draft are touched.
"""

from django.db import migrations
from django.utils import timezone

BATCH = {
    "Course": ["the-resurrection"],
    "ReadingPlan": ["gospel-of-john", "psalms-for-hard-days"],
}


def publish(apps, schema_editor):
    now = timezone.now()
    for model_name, slugs in BATCH.items():
        model = apps.get_model("learn", model_name)
        model.objects.filter(slug__in=slugs, status="draft").update(
            status="published", published_at=now
        )


class Migration(migrations.Migration):
    dependencies = [("learn", "0003_publish_starter_content")]

    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
