"""Point the "A life of prayer" lesson at the prayer list, not the prayer wall.

The prayer wall is switched off for now, so the lesson's "See also" link to
/prayer-wall/ was broken. The seed files now link to "Pray for three friends"
(/prayer/), but load_learning_seed only creates missing rows, so this mends
the lessons already in the database. A lesson an editor has reworded is left
as it is.
"""

from django.db import migrations

COURSE = "how-to-pray"
LESSON = "a-life-of-prayer"
CHANGES = {
    "en": (
        " and the [prayer wall](/prayer-wall/)",
        " and [Pray for three friends](/prayer/)",
    ),
    "es": (
        " y el [muro de oración](/prayer-wall/)",
        " y [Ora por tres amigos](/prayer/)",
    ),
    "pt": (
        " e o [mural de oração](/prayer-wall/)",
        " e [Ore por três amigos](/prayer/)",
    ),
}


def mend(apps, schema_editor):
    Lesson = apps.get_model("learn", "Lesson")
    for language, (old, new) in CHANGES.items():
        for lesson in Lesson.objects.filter(
            course__slug=COURSE, course__language=language, slug=LESSON
        ):
            if old in lesson.body:
                lesson.body = lesson.body.replace(old, new, 1)
                lesson.save(update_fields=["body"])


class Migration(migrations.Migration):
    dependencies = [("learn", "0006_publish_content_plan")]

    operations = [migrations.RunPython(mend, migrations.RunPython.noop)]
