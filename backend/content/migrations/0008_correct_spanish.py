"""Correct mistakes in the Spanish articles, guides and testimonies already in the database.

load_content_seed only creates missing rows, so the corrected seed files never
reach rows that are already live. This makes the same changes to them. Text
an editor has reworded is left as it is.
"""

from django.db import migrations

# (model, slug, old, new)
CHANGES = [
    (
        "Article",
        "john-14-6-explained",
        "Solo por Mí se llega al Padre. (JHN.14.6)",
        "Solo por Mí se llega al Padre». (JHN.14.6)",
    ),
    (
        "Article",
        "why-was-jesus-born",
        "Cristo, el Señor. (LUK.2.10-11)",
        "Cristo, el Señor». (LUK.2.10-11)",
    ),
    (
        "Guide",
        "easter-invitation",
        "y quedan en verse afuera",
        "y queden en verse afuera",
    ),
    (
        "Guide",
        "scared-to-share",
        "[Escribe tu historia en 3 minutos]",
        "[Escribe tu historia de 3 minutos]",
    ),
    ("Guide", "i-want-to-follow-jesus", "invítale a", "invítalo a"),
    ("Guide", "i-want-to-follow-jesus", "Invítale a", "Invítalo a"),
    ("Guide", "i-want-to-follow-jesus", "Anímale a", "Anímalo a"),
    (
        "Story",
        "john-newton-amazing-grace",
        "sirvió como cura en Olney",
        "sirvió como pastor auxiliar en Olney",
    ),
]


def mend(row, fields, old, new):
    changed = [name for name in fields if old in getattr(row, name)]
    for name in changed:
        setattr(row, name, getattr(row, name).replace(old, new))
    if changed:
        row.save(update_fields=changed)


def correct(apps, schema_editor):
    for model, slug, old, new in CHANGES:
        fields = ["summary", "body"]
        if model == "Story":
            fields += ["before", "turning_point", "after"]
        rows = apps.get_model("content", model).objects
        for row in rows.filter(language="es", slug=slug):
            mend(row, fields, old, new)


class Migration(migrations.Migration):
    dependencies = [("content", "0007_reviewed_by")]

    operations = [migrations.RunPython(correct, migrations.RunPython.noop)]
