"""Publish the Gospel of Mark plan on a fresh database.

On an existing database the release command creates it already published; on a
fresh one, migration 0002 loads every seed file as a draft. Only rows still in
draft are touched.
"""

from django.db import migrations
from django.utils import timezone


def publish(apps, schema_editor):
    ReadingPlan = apps.get_model("learn", "ReadingPlan")
    ReadingPlan.objects.filter(slug="gospel-of-mark", status="draft").update(
        status="published", published_at=timezone.now()
    )


class Migration(migrations.Migration):
    dependencies = [("learn", "0009_lesson_discussion")]

    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
