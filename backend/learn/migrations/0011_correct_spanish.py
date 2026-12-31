"""Correct mistakes in the Spanish courses and plans already in the database.

load_learning_seed only creates missing rows, so the corrected seed files never
reach rows that are already live. This makes the same changes to them. Text
an editor has reworded is left as it is.
"""

from django.db import migrations

# (course or plan, old, new)
CHANGES = [
    (
        "is-there-a-god",
        "no es lo mismo que que lo esté",
        "no es lo mismo que estar mal de verdad",
    ),
    (
        "is-there-a-god",
        "todo lo demás depende de conocerle",
        "todo lo demás depende de conocerlo",
    ),
    ("is-there-a-god", "¿querría conocerle?", "¿querría conocerlo?"),
    (
        "is-there-a-god",
        "Para que Le buscaran y Le encontraran",
        "Para que Lo buscaran y Lo encontraran",
    ),
    (
        "is-there-a-god",
        "Para que nunca Le encontraran",
        "Para que nunca Lo encontraran",
    ),
    (
        "is-there-a-god",
        "para que Le buscaran, y que no",
        "para que Lo buscaran, y que no",
    ),
    (
        "is-there-a-god",
        "quienes Le buscan de todo corazón Le encontrarán",
        "quienes Lo buscan de todo corazón Lo encontrarán",
    ),
    (
        "is-there-a-god",
        "y se Le puede conocer personalmente",
        "y se Lo puede conocer personalmente",
    ),
    (
        "can-i-trust-the-bible",
        "Sus seguidores Le adoraron",
        "Sus seguidores Lo adoraron",
    ),
    (
        "christianity-and-other-religions",
        "llamarle Hijo de Dios",
        "llamarlo Hijo de Dios",
    ),
    (
        "following-jesus",
        "Le tienes a Él, y tienes vida",
        "Lo tienes a Él, y tienes vida",
    ),
    ("following-jesus", "Jesús le envió a casa", "Jesús lo envió a casa"),
    (
        "how-to-read-the-bible",
        "a las personas para conocerle",
        "a las personas para que Lo conocieran",
    ),
    (
        "how-to-read-the-bible",
        "Los Evangelios Le muestran",
        "Los Evangelios Lo muestran",
    ),
    (
        "how-to-read-the-bible",
        "Rechazaron a Pablo sin escucharle",
        "Rechazaron a Pablo sin escucharlo",
    ),
    (
        "how-to-read-the-bible",
        "Un versículo sacado de su lugar puede hacerse decir casi cualquier cosa",
        "A un versículo sacado de su lugar se le puede hacer decir casi cualquier cosa",
    ),
    (
        "where-is-god-in-suffering",
        "sabía que iba a resucitarle",
        "sabía que iba a resucitarlo",
    ),
    (
        "where-is-god-in-suffering",
        "Su familia no Le entendió, un amigo Le traicionó",
        "Su familia no Lo entendió, un amigo Lo traicionó",
    ),
    (
        "where-is-god-in-suffering",
        "Los hermanos de José le vendieron",
        "Los hermanos de José lo vendieron",
    ),
    (
        "where-is-god-in-suffering",
        "Dios le levantó para gobernar",
        "Dios lo levantó para gobernar",
    ),
    ("where-is-god-in-suffering", "primero acompáñale", "primero acompáñalo"),
    ("where-is-god-in-suffering", "Acompañarle primero", "Acompañarlo primero"),
    (
        "where-is-god-in-suffering",
        "Les hace ignorar el sufrimiento",
        "Los hace ignorar el sufrimiento",
    ),
    ("where-is-god-in-suffering", "Les mueve a cuidar", "Los mueve a cuidar"),
    ("who-is-jesus", "qué significa seguirle", "qué significa seguirlo"),
    ("who-is-jesus", "piedras para matarle", "piedras para matarlo"),
    ("who-is-jesus", "que Le habían visto vivo", "que Lo habían visto vivo"),
    ("who-is-jesus", "Cómo es seguirle", "Cómo es seguirlo"),
    ("who-is-jesus", "Seguirle significa", "Seguirlo significa"),
    ("who-is-jesus", "y seguirle cada día", "y seguirlo cada día"),
    (
        "sharing-your-faith",
        "una puerta al mensaje y lo diera a conocer con claridad",
        "una puerta al mensaje y que Pablo lo diera a conocer con claridad",
    ),
    ("meet-jesus", "La Palabra se hizo carne", "El Verbo se hizo carne"),
    ("meet-jesus", "La Palabra que estaba con Dios", "El Verbo que estaba con Dios"),
    ("gospel-of-john", "La Palabra se hizo carne", "El Verbo se hizo carne"),
]


def mend(row, fields, old, new):
    changed = [name for name in fields if old in getattr(row, name)]
    for name in changed:
        setattr(row, name, getattr(row, name).replace(old, new))
    if changed:
        row.save(update_fields=changed)


def correct(apps, schema_editor):
    Lesson = apps.get_model("learn", "Lesson")
    PlanDay = apps.get_model("learn", "PlanDay")
    Course = apps.get_model("learn", "Course")
    for slug, old, new in CHANGES:
        for course in Course.objects.filter(language="es", slug=slug):
            mend(course, ("summary", "body"), old, new)
        for lesson in Lesson.objects.filter(course__language="es", course__slug=slug):
            mend(lesson, ("title", "summary", "body"), old, new)
            for question in lesson.questions.all():
                mend(question, ("prompt", "explanation"), old, new)
                choices = [choice.replace(old, new) for choice in question.choices]
                if choices != question.choices:
                    question.choices = choices
                    question.save(update_fields=["choices"])
        for day in PlanDay.objects.filter(plan__language="es", plan__slug=slug):
            mend(day, ("title", "note"), old, new)


class Migration(migrations.Migration):
    dependencies = [("learn", "0010_publish_gospel_of_mark")]

    operations = [migrations.RunPython(correct, migrations.RunPython.noop)]
