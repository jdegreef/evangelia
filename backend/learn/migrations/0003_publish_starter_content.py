"""Publish the starter course, reading plans and presentation (James approved them, 2026-12-15).

Runs once, on the deploy that brings it. Only rows still in draft are
published, so a piece an editor has since unpublished or changed is left as
it is. Testimonies are not touched: the SAMPLE ones stay development-only.
"""

from django.db import migrations
from django.utils import timezone

STARTER = {
    "Course": ["sharing-your-faith"],
    "ReadingPlan": ["meet-jesus", "first-steps"],
    "Presentation": ["sharing-your-faith-session"],
}


def publish(apps, schema_editor):
    now = timezone.now()
    for model_name, slugs in STARTER.items():
        model = apps.get_model("learn", model_name)
        model.objects.filter(slug__in=slugs, status="draft").update(
            status="published", published_at=now
        )


class Migration(migrations.Migration):
    dependencies = [("learn", "0002_starter_content")]

    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
