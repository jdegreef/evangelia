"""Take the prayer wall link out of the live "Use Evangelia with a friend" guides.

The prayer wall is switched off for now. The seed files lost the sentence that
sends readers there, but load_content_seed only creates missing rows, so this
removes the same sentence from rows already in the database. A guide an editor
has reworded is left as it is.
"""

from django.db import migrations

SLUG = "use-evangelia-with-a-friend"
SENTENCES = [
    (
        "ar",
        " ويمكنك أيضًا أن تضيف حاجته إلى [حائط الصلاة](/ar/prayer-wall/)، دون أسماء أو تفاصيل خاصة.",
    ),
    (
        "en",
        " You can also add their need to the [prayer wall](/prayer-wall/), without names or private details.",
    ),
    (
        "es",
        " También puedes poner su necesidad en el [muro de oración](/es/prayer-wall/), sin nombres ni detalles privados.",
    ),
    (
        "fa",
        " همچنین می\u200cتوانید نیاز او را بدون نام یا جزئیات خصوصی به [دیوار دعا](/fa/prayer-wall/) اضافه کنید.",
    ),
    (
        "fr",
        " Vous pouvez aussi déposer son besoin sur le [mur de prière](/fr/prayer-wall/), sans nom ni détail privé.",
    ),
    (
        "hi",
        " आप उनकी ज़रूरत [प्रार्थना दीवार](/hi/prayer-wall/) पर भी जोड़ सकते हैं, नाम या निजी जानकारी के बिना।",
    ),
    (
        "id",
        " Anda juga bisa menuliskan kebutuhan mereka di [dinding doa](/id/prayer-wall/), tanpa nama atau hal pribadi.",
    ),
    (
        "ja",
        "名前や個人的な詳細を伏せたうえで、その人の必要を[祈りの壁](/ja/prayer-wall/)に書き込むこともできます。",
    ),
    (
        "ko",
        " 이름이나 사적인 내용 없이 친구의 기도 제목을 [기도 벽](/ko/prayer-wall/)에 올릴 수도 있습니다.",
    ),
    (
        "pt",
        " Você também pode colocar o pedido no [mural de oração](/pt/prayer-wall/), sem nomes nem detalhes particulares.",
    ),
    (
        "ru",
        " Можно также добавить нужду друга на [стену молитв](/ru/prayer-wall/) — без имён и личных подробностей.",
    ),
    (
        "sw",
        " Unaweza pia kuweka hitaji lake kwenye [ukuta wa maombi](/sw/prayer-wall/), bila majina wala mambo ya faragha.",
    ),
    (
        "tl",
        " Puwede mo ring idagdag ang pangangailangan niya sa [pader ng panalangin](/tl/prayer-wall/), nang walang pangalan o pribadong detalye.",
    ),
    (
        "zh",
        "你也可以把对方的需要放到[祷告墙](/zh/prayer-wall/)上，但不要写名字或私人细节。",
    ),
]


def remove(apps, schema_editor):
    Guide = apps.get_model("content", "Guide")
    for language, sentence in SENTENCES:
        for guide in Guide.objects.filter(slug=SLUG, language=language):
            if sentence in guide.body:
                guide.body = guide.body.replace(sentence, "", 1)
                guide.save(update_fields=["body"])


class Migration(migrations.Migration):
    dependencies = [("content", "0004_submission_three_parts")]

    operations = [migrations.RunPython(remove, migrations.RunPython.noop)]
