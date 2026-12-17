"""Take the stray quotation marks off seeded titles and summaries.

Some seed files wrote their title YAML style, wholly in double quotes
("Romans 8:28 explained: …"), and load_content_seed kept the quotes, so the
page title, search result and social card all showed them. The loader now
reads such values without their quotes; this mends the rows already loaded,
which the loader never touches. Only a value that is one quoted string from
end to end is changed.
"""

import json

from django.db import migrations

FIELDS = ("title", "summary")


def unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            found = json.loads(value)
        except ValueError:
            return value
        if isinstance(found, str):
            return found
    return value


def mend(apps, schema_editor):
    for name in ("Article", "Guide"):
        model = apps.get_model("content", name)
        for row in model.objects.filter(title__startswith='"') | model.objects.filter(
            summary__startswith='"'
        ):
            changed = [f for f in FIELDS if unquote(getattr(row, f)) != getattr(row, f)]
            for field in changed:
                setattr(row, field, unquote(getattr(row, field)))
            if changed:
                row.save(update_fields=changed)


class Migration(migrations.Migration):
    dependencies = [("content", "0005_remove_prayer_wall_link")]

    operations = [migrations.RunPython(mend, migrations.RunPython.noop)]
