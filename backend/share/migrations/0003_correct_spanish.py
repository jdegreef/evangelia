"""Correct mistakes in the Spanish share pages already in the database.

load_share_seed only creates missing rows, so the corrected seed files never
reach rows that are already live. This makes the same changes to them. Text
an editor has reworded is left as it is.
"""

from django.db import migrations

# (resource, old, new)
CHANGES = [
    (
        "healing",
        "Órales por ti o por alguien a quien amas",
        "Conviértelos en oración por ti o por alguien a quien amas",
    ),
    ("talking-with-spiritual-but-not-religious", "invítale a", "invítalo a"),
    ("talking-with-spiritual-but-not-religious", "Invítale a", "Invítalo a"),
    ("talking-with-someone-hurt-by-church", "No le presiones", "No lo presiones"),
    ("talking-with-someone-hurt-by-church", "Anímale a", "Anímalo a"),
    (
        "talking-with-someone-grieving-or-ill",
        "perder a alguien que amo?",
        "perder a un ser querido?",
    ),
    (
        "talking-with-a-friend-into-spiritism",
        "perder a alguien que amo?",
        "perder a un ser querido?",
    ),
]


def mend(row, fields, old, new):
    changed = [name for name in fields if old in getattr(row, name)]
    for name in changed:
        setattr(row, name, getattr(row, name).replace(old, new))
    if changed:
        row.save(update_fields=changed)


def correct(apps, schema_editor):
    Resource = apps.get_model("share", "Resource")
    for slug, old, new in CHANGES:
        for resource in Resource.objects.filter(language="es", slug=slug):
            mend(resource, ("summary", "intro", "closing", "share_text"), old, new)
            for section in resource.sections.all():
                mend(section, ("heading", "body"), old, new)


class Migration(migrations.Migration):
    dependencies = [("share", "0002_verses_kind")]

    operations = [migrations.RunPython(correct, migrations.RunPython.noop)]
