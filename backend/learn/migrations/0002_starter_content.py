"""Load the starter course, reading plans and presentation as drafts (learn/seeding.py)."""

from django.db import migrations


def forwards(apps, schema_editor):
    from learn.seeding import load

    load(apps.get_model)


class Migration(migrations.Migration):
    dependencies = [("learn", "0001_initial")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
