"""Correct claims that went too far in three courses already in the database.

load_learning_seed only creates missing rows, so the corrected seed files never
reach courses that are already live. This makes the same changes to them. Text
an editor has reworded is left as it is.
"""

from django.db import migrations

# (language, course, lesson, old, new)
BODIES = [
    (
        "en",
        "is-there-a-god",
        "god-of-the-gaps",
        "For them, science was thinking God's thoughts after him.",
        "For them, science was a way of discovering what God had made.",
    ),
    (
        "es",
        "is-there-a-god",
        "god-of-the-gaps",
        "Para ellos, la ciencia era pensar los pensamientos de Dios después de Él.",
        "Para ellos, la ciencia era una manera de descubrir lo que Dios había hecho.",
    ),
    (
        "pt",
        "is-there-a-god",
        "god-of-the-gaps",
        "Para eles, a ciência era pensar os pensamentos de Deus depois Dele.",
        "Para eles, a ciência era uma forma de descobrir o que Deus tinha feito.",
    ),
    (
        "en",
        "the-resurrection",
        "the-empty-tomb",
        "But the empty tomb is a firm fact that any explanation has to account for.",
        "But it is strong evidence that any explanation has to account for.",
    ),
    (
        "en",
        "the-resurrection",
        "he-appeared",
        "But hallucinations are private experiences; groups do not share the same one.",
        "But hallucinations are normally private experiences, not shared in "
        "detail by a whole group.",
    ),
    (
        "es",
        "the-resurrection",
        "the-empty-tomb",
        "Pero la tumba vacía es un hecho firme que cualquier explicación "
        "tiene que tener en cuenta.",
        "Pero es una evidencia fuerte que cualquier explicación tiene que "
        "tener en cuenta.",
    ),
    (
        "es",
        "the-resurrection",
        "he-appeared",
        "Pero las alucinaciones son experiencias privadas; los grupos no "
        "comparten la misma.",
        "Pero las alucinaciones normalmente son experiencias privadas, que un "
        "grupo entero no comparte en detalle.",
    ),
    (
        "pt",
        "the-resurrection",
        "the-empty-tomb",
        "Mas o túmulo vazio é um fato firme que qualquer explicação precisa "
        "levar em conta.",
        "Mas é uma evidência forte que qualquer explicação precisa levar em conta.",
    ),
    (
        "pt",
        "the-resurrection",
        "he-appeared",
        "Mas as alucinações são experiências individuais; grupos não "
        "compartilham a mesma alucinação.",
        "Mas as alucinações normalmente são experiências individuais, que um "
        "grupo inteiro não compartilha em detalhes.",
    ),
    (
        "en",
        "who-is-jesus",
        "he-is-risen",
        "Most historians who study the period, including many who are not "
        "Christians, accept these facts:",
        "Most scholars who study the question, including many who are not "
        "Christians, accept most of these facts. The empty tomb is the most "
        "debated:",
    ),
    (
        "en",
        "who-is-jesus",
        "he-is-risen",
        "By whom, and why would the disciples then die for a lie? Did the "
        "women go to the wrong tomb? Then the authorities could simply have "
        "produced the body. Were the appearances hallucinations? "
        "Hallucinations don't happen to groups, and they don't empty tombs.",
        "By whom, and why would the disciples then suffer for a lie? Did the "
        "women go to the wrong tomb? Then the authorities could simply have "
        "produced the body. Were the appearances hallucinations? "
        "Hallucinations are normally private, and they don't empty tombs.",
    ),
    (
        "en",
        "who-is-jesus",
        "he-is-risen",
        "The main reason people reject it is a belief that miracles can't happen.",
        "Many people reject it because they believe miracles can't happen.",
    ),
    (
        "es",
        "who-is-jesus",
        "he-is-risen",
        "La mayoría de los historiadores que estudian la época, incluidos "
        "muchos que no son cristianos, aceptan estos hechos:",
        "La mayoría de los estudiosos que examinan la cuestión, incluidos "
        "muchos que no son cristianos, aceptan casi todos estos hechos. El "
        "más debatido es la tumba vacía:",
    ),
    (
        "es",
        "who-is-jesus",
        "he-is-risen",
        "¿Quién, y por qué morirían luego los discípulos por una mentira? "
        "¿Fueron las mujeres a la tumba equivocada? Entonces las autoridades "
        "habrían podido mostrar el cuerpo. ¿Fueron alucinaciones las "
        "apariciones? Los grupos no comparten alucinaciones, y las "
        "alucinaciones no vacían tumbas.",
        "¿Quién, y por qué sufrirían luego los discípulos por una mentira? "
        "¿Fueron las mujeres a la tumba equivocada? Entonces las autoridades "
        "habrían podido mostrar el cuerpo. ¿Fueron alucinaciones las "
        "apariciones? Las alucinaciones normalmente son privadas, y no vacían "
        "tumbas.",
    ),
    (
        "es",
        "who-is-jesus",
        "he-is-risen",
        "La razón principal para rechazarla es la creencia de que los "
        "milagros no pueden ocurrir.",
        "Muchos la rechazan porque creen que los milagros no pueden ocurrir.",
    ),
    (
        "pt",
        "who-is-jesus",
        "he-is-risen",
        "A maioria dos historiadores que estudam o período, incluindo muitos "
        "que não são cristãos, aceita estes fatos:",
        "A maioria dos estudiosos que examinam a questão, incluindo muitos "
        "que não são cristãos, aceita quase todos estes fatos. O mais "
        "debatido é o túmulo vazio:",
    ),
    (
        "pt",
        "who-is-jesus",
        "he-is-risen",
        "Por quem, e por que os discípulos depois morreriam por uma mentira? "
        "As mulheres foram ao túmulo errado? Então as autoridades poderiam "
        "simplesmente ter mostrado o corpo. As aparições foram alucinações? "
        "Grupos não compartilham alucinações, e alucinações não esvaziam "
        "túmulos.",
        "Por quem, e por que os discípulos depois sofreriam por uma mentira? "
        "As mulheres foram ao túmulo errado? Então as autoridades poderiam "
        "simplesmente ter mostrado o corpo. As aparições foram alucinações? "
        "Alucinações normalmente são particulares, e não esvaziam túmulos.",
    ),
    (
        "pt",
        "who-is-jesus",
        "he-is-risen",
        "O principal motivo para rejeitá-la é a crença de que milagres não "
        "podem acontecer.",
        "Muitos a rejeitam porque creem que milagres não podem acontecer.",
    ),
]

CHOICES = [
    (
        "en",
        "who-is-jesus",
        "he-is-risen",
        "Groups don't share hallucinations, and hallucinations don't empty tombs",
        "Hallucinations are normally private, and they don't empty tombs",
    ),
    (
        "es",
        "who-is-jesus",
        "he-is-risen",
        "Los grupos no comparten alucinaciones, y estas no vacían tumbas",
        "Las alucinaciones normalmente son privadas, y no vacían tumbas",
    ),
    (
        "pt",
        "who-is-jesus",
        "he-is-risen",
        "Grupos não compartilham alucinações, e alucinações não esvaziam túmulos",
        "Alucinações normalmente são particulares, e não esvaziam túmulos",
    ),
]


def lessons(apps, language, course, lesson):
    Lesson = apps.get_model("learn", "Lesson")
    return Lesson.objects.filter(
        course__language=language, course__slug=course, slug=lesson
    )


def correct(apps, schema_editor):
    for language, course, slug, old, new in BODIES:
        for lesson in lessons(apps, language, course, slug):
            if old in lesson.body:
                lesson.body = lesson.body.replace(old, new, 1)
                lesson.save(update_fields=["body"])
    for language, course, slug, old, new in CHOICES:
        for lesson in lessons(apps, language, course, slug):
            for question in lesson.questions.all():
                if old in question.choices:
                    question.choices = [
                        new if choice == old else choice for choice in question.choices
                    ]
                    question.save(update_fields=["choices"])


class Migration(migrations.Migration):
    dependencies = [("learn", "0007_remove_prayer_wall_link")]

    operations = [migrations.RunPython(correct, migrations.RunPython.noop)]
