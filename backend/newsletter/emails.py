"""Building and sending the weekly email and its confirmation."""

import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.utils import timezone

from content.models import Entry, TopicTranslation
from scripture import bible, lookup

from .models import Delivery, Digest, Subscriber

log = logging.getLogger(__name__)

TEXT = {
    "en": {
        "confirm_subject": "Confirm your Evangelia weekly email",
        "confirm_intro": "Please confirm that you would like Evangelia's weekly email: one question, one true story and one verse from Scripture, once a week.",
        "confirm_button": "Yes, send it to me",
        "confirm_ignore": "If you didn't ask for this, ignore this email and you won't hear from us.",
        "subject": "Evangelia this week",
        "question": "This week's question",
        "read_answer": "Read the answer",
        "story": "A true testimony",
        "read_story": "Read the testimony",
        "verse": "A verse to keep",
        "why": "You're receiving this because you signed up at evangelia.life.",
        "unsubscribe": "Unsubscribe",
        "credit": "Scripture from the Open Word Bible (public domain).",
    },
    "es": {
        "confirm_subject": "Confirma tu correo semanal de Evangelia",
        "confirm_intro": "Confirma que quieres recibir el correo semanal de Evangelia: una pregunta, una historia verdadera y un versículo de las Escrituras, una vez por semana.",
        "confirm_button": "Sí, envíamelo",
        "confirm_ignore": "Si no lo pediste, ignora este correo y no volverás a saber de nosotros.",
        "subject": "Evangelia esta semana",
        "question": "La pregunta de la semana",
        "read_answer": "Leer la respuesta",
        "story": "Un testimonio verdadero",
        "read_story": "Leer el testimonio",
        "verse": "Un versículo para guardar",
        "why": "Recibes este correo porque te suscribiste en evangelia.life.",
        "unsubscribe": "Cancelar la suscripción",
        "credit": "Escrituras de la Open Word Bible (dominio público).",
    },
    "pt": {
        "confirm_subject": "Confirme seu e-mail semanal do Evangelia",
        "confirm_intro": "Confirme que você quer receber o e-mail semanal do Evangelia: uma pergunta, uma história verdadeira e um versículo das Escrituras, uma vez por semana.",
        "confirm_button": "Sim, quero receber",
        "confirm_ignore": "Se você não pediu isto, ignore este e-mail e não entraremos mais em contato.",
        "subject": "Evangelia esta semana",
        "question": "A pergunta da semana",
        "read_answer": "Ler a resposta",
        "story": "Um testemunho verdadeiro",
        "read_story": "Ler o testemunho",
        "verse": "Um versículo para guardar",
        "why": "Você está recebendo este e-mail porque se inscreveu em evangelia.life.",
        "unsubscribe": "Cancelar inscrição",
        "credit": "Escrituras da Open Word Bible (domínio público).",
    },
    "fr": {
        "confirm_subject": "Confirmez votre courriel hebdomadaire d’Evangelia",
        "confirm_intro": "Confirmez que vous souhaitez recevoir le courriel hebdomadaire d’Evangelia : une question, une histoire vraie et un verset de l’Écriture, une fois par semaine.",
        "confirm_button": "Oui, envoyez-le-moi",
        "confirm_ignore": "Si vous n’avez rien demandé, ignorez ce courriel : vous n’aurez plus de nouvelles de nous.",
        "subject": "Evangelia cette semaine",
        "question": "La question de la semaine",
        "read_answer": "Lire la réponse",
        "story": "Un témoignage vrai",
        "read_story": "Lire le témoignage",
        "verse": "Un verset à garder",
        "why": "Vous recevez ce courriel parce que vous vous êtes inscrit sur evangelia.life.",
        "unsubscribe": "Se désabonner",
        "credit": "Écritures tirées de la Open Word Bible (domaine public).",
    },
    "id": {
        "confirm_subject": "Konfirmasi email mingguan Evangelia Anda",
        "confirm_intro": "Konfirmasikan bahwa Anda ingin menerima email mingguan Evangelia: satu pertanyaan, satu kisah nyata, dan satu ayat Kitab Suci, seminggu sekali.",
        "confirm_button": "Ya, kirimkan kepada saya",
        "confirm_ignore": "Jika Anda tidak memintanya, abaikan saja email ini dan Anda tidak akan menerima kabar lagi dari kami.",
        "subject": "Evangelia minggu ini",
        "question": "Pertanyaan minggu ini",
        "read_answer": "Baca jawabannya",
        "story": "Sebuah kisah nyata",
        "read_story": "Baca kisahnya",
        "verse": "Ayat untuk diingat",
        "why": "Anda menerima email ini karena Anda mendaftar di evangelia.life.",
        "unsubscribe": "Berhenti berlangganan",
        "credit": "Kitab Suci dari Open Word Bible (domain publik).",
    },
    "sw": {
        "confirm_subject": "Thibitisha barua pepe yako ya kila wiki ya Evangelia",
        "confirm_intro": "Thibitisha kwamba unataka kupokea barua pepe ya kila wiki ya Evangelia: swali moja, hadithi moja ya kweli, na mstari mmoja wa Maandiko, mara moja kwa wiki.",
        "confirm_button": "Ndiyo, nitumie",
        "confirm_ignore": "Kama hukuomba hili, puuza tu barua pepe hii na hutapokea ujumbe mwingine kutoka kwetu.",
        "subject": "Evangelia wiki hii",
        "question": "Swali la wiki hii",
        "read_answer": "Soma jibu",
        "story": "Hadithi ya kweli",
        "read_story": "Soma hadithi",
        "verse": "Mstari wa kukumbuka",
        "why": "Unapokea barua pepe hii kwa sababu ulijiandikisha kwenye evangelia.life.",
        "unsubscribe": "Jiondoe",
        "credit": "Maandiko kutoka Open Word Bible (mali ya umma).",
    },
    "hi": {
        "confirm_subject": "Evangelia के साप्ताहिक ईमेल की पुष्टि करें",
        "confirm_intro": "कृपया पुष्टि करें कि आप Evangelia का साप्ताहिक ईमेल पाना चाहते हैं: हर सप्ताह एक प्रश्न, एक सच्ची गवाही और पवित्रशास्त्र का एक पद।",
        "confirm_button": "हाँ, मुझे भेजें",
        "confirm_ignore": "यदि आपने यह नहीं माँगा था, तो इस ईमेल को अनदेखा करें। आपको हमसे कोई और संदेश नहीं मिलेगा।",
        "subject": "इस सप्ताह Evangelia",
        "question": "इस सप्ताह का प्रश्न",
        "read_answer": "उत्तर पढ़ें",
        "story": "एक सच्ची गवाही",
        "read_story": "गवाही पढ़ें",
        "verse": "याद रखने के लिए एक पद",
        "why": "आपको यह ईमेल इसलिए मिल रहा है क्योंकि आपने evangelia.life पर साइन अप किया था।",
        "unsubscribe": "सदस्यता समाप्त करें",
        "credit": "पवित्रशास्त्र ओपन वर्ड बाइबल से (सार्वजनिक डोमेन)।",
    },
    "zh": {
        "confirm_subject": "请确认订阅 Evangelia 每周邮件",
        "confirm_intro": "请确认您希望收到 Evangelia 的每周邮件：每周一个问题、一个真实见证和一节经文。",
        "confirm_button": "是的，请发给我",
        "confirm_ignore": "如果这不是您申请的，请忽略这封邮件。您不会再收到我们的任何邮件。",
        "subject": "本周的 Evangelia",
        "question": "本周问题",
        "read_answer": "阅读回答",
        "story": "一个真实见证",
        "read_story": "阅读见证",
        "verse": "一节值得记住的经文",
        "why": "您收到这封邮件，是因为您在 evangelia.life 上订阅了。",
        "unsubscribe": "取消订阅",
        "credit": "经文出自开放圣经（Open Word Bible，公有领域）。",
    },
    "ar": {
        "confirm_subject": "أكِّد اشتراكك في رسالة Evangelia الأسبوعية",
        "confirm_intro": "من فضلك أكِّد أنك تريد أن تصلك رسالة Evangelia الأسبوعية: كل أسبوع سؤال، وشهادة حقيقية، وآية من الكتاب المقدس.",
        "confirm_button": "نعم، أرسلوها إليّ",
        "confirm_ignore": "إن لم تطلب هذا، فتجاهل هذه الرسالة. لن تصلك منا أي رسالة أخرى.",
        "subject": "Evangelia هذا الأسبوع",
        "question": "سؤال الأسبوع",
        "read_answer": "اقرأ الإجابة",
        "story": "شهادة حقيقية",
        "read_story": "اقرأ الشهادة",
        "verse": "آية لتحفظها",
        "why": "تصلك هذه الرسالة لأنك اشتركت على evangelia.life.",
        "unsubscribe": "إلغاء الاشتراك",
        "credit": "الآيات من الكتاب المقدس المفتوح (Open Word Bible، ملكية عامة).",
    },
    "fa": {
        "confirm_subject": "عضویت در ایمیل هفتگی Evangelia را تأیید کنید",
        "confirm_intro": "لطفاً تأیید کنید که می‌خواهید ایمیل هفتگی Evangelia را دریافت کنید: هر هفته یک پرسش، یک شهادت واقعی و یک آیه از کتاب‌مقدس.",
        "confirm_button": "بله، برایم بفرستید",
        "confirm_ignore": "اگر شما این را درخواست نکرده‌اید، این ایمیل را نادیده بگیرید. پیام دیگری از ما دریافت نخواهید کرد.",
        "subject": "Evangelia این هفته",
        "question": "پرسش این هفته",
        "read_answer": "خواندن پاسخ",
        "story": "یک شهادت واقعی",
        "read_story": "خواندن شهادت",
        "verse": "آیه‌ای برای به خاطر سپردن",
        "why": "این ایمیل را دریافت می‌کنید چون در evangelia.life عضو شده‌اید.",
        "unsubscribe": "لغو عضویت",
        "credit": "آیات از کتاب‌مقدس آزاد (Open Word Bible، مالکیت عمومی).",
    },
    "tl": {
        "confirm_subject": "Kumpirmahin ang lingguhang email ng Evangelia",
        "confirm_intro": "Pakikumpirma na gusto mong matanggap ang lingguhang email ng Evangelia: isang tanong, isang totoong patotoo at isang talata mula sa Bibliya bawat linggo.",
        "confirm_button": "Oo, ipadala sa akin",
        "confirm_ignore": "Kung hindi ikaw ang humiling nito, huwag mo nang pansinin ang email na ito. Wala ka nang matatanggap mula sa amin.",
        "subject": "Evangelia ngayong linggo",
        "question": "Ang tanong ngayong linggo",
        "read_answer": "Basahin ang sagot",
        "story": "Isang totoong patotoo",
        "read_story": "Basahin ang patotoo",
        "verse": "Isang talatang dapat tandaan",
        "why": "Natatanggap mo ang email na ito dahil nag-sign up ka sa evangelia.life.",
        "unsubscribe": "Huminto sa pagtanggap",
        "credit": "Mga talata mula sa Open Word Bible (pampublikong pag-aari).",
    },
    "ko": {
        "confirm_subject": "Evangelia 주간 이메일 구독을 확인해 주세요",
        "confirm_intro": "Evangelia 주간 이메일을 받기 원하시는지 확인해 주세요. 매주 질문 하나, 실제 간증 하나, 성경 말씀 한 구절을 보내 드립니다.",
        "confirm_button": "네, 받겠습니다",
        "confirm_ignore": "직접 신청하지 않으셨다면 이 이메일을 무시하셔도 됩니다. 더 이상 연락드리지 않습니다.",
        "subject": "이번 주 Evangelia",
        "question": "이번 주의 질문",
        "read_answer": "답변 읽기",
        "story": "실제 간증",
        "read_story": "간증 읽기",
        "verse": "마음에 새길 말씀",
        "why": "evangelia.life에서 구독하셨기 때문에 이 이메일을 받으셨습니다.",
        "unsubscribe": "구독 취소",
        "credit": "성경 구절: 오픈 워드 바이블(Open Word Bible, 퍼블릭 도메인).",
    },
    "ru": {
        "confirm_subject": "Подтвердите подписку на еженедельное письмо Evangelia",
        "confirm_intro": "Пожалуйста, подтвердите, что хотите получать еженедельное письмо Evangelia: каждую неделю один вопрос, одно правдивое свидетельство и один стих из Библии.",
        "confirm_button": "Да, присылайте",
        "confirm_ignore": "Если вы не подписывались, просто не обращайте внимания на это письмо. Больше писем от нас не будет.",
        "subject": "Evangelia на этой неделе",
        "question": "Вопрос недели",
        "read_answer": "Читать ответ",
        "story": "Правдивое свидетельство",
        "read_story": "Читать свидетельство",
        "verse": "Стих, который стоит запомнить",
        "why": "Вы получили это письмо, потому что подписались на evangelia.life.",
        "unsubscribe": "Отписаться",
        "credit": "Стихи из Open Word Bible (общественное достояние).",
    },
    "ja": {
        "confirm_subject": "Evangeliaの週刊メールの登録を確認してください",
        "confirm_intro": "Evangeliaの週刊メールを受け取るかどうか確認してください。毎週、問い一つ、本当の証し一つ、聖書の言葉一つをお届けします。",
        "confirm_button": "はい、受け取ります",
        "confirm_ignore": "お心当たりがない場合は、このメールを無視してください。今後こちらからメールが届くことはありません。",
        "subject": "今週のEvangelia",
        "question": "今週の問い",
        "read_answer": "答えを読む",
        "story": "本当の証し",
        "read_story": "証しを読む",
        "verse": "心に留めたい聖句",
        "why": "evangelia.lifeで登録されたため、このメールをお送りしています。",
        "unsubscribe": "配信停止",
        "credit": "聖句はオープン・ワード・バイブル（Open Word Bible、パブリックドメイン）より。",
    },
}


def text(language: str) -> dict:
    return TEXT.get(language, TEXT["en"])


def site_url(language: str, path: str) -> str:
    """A page on the site in a language: English has no prefix, others /<code>/."""
    prefix = "" if language == settings.CONTENT_LANGUAGES[0] else f"/{language}"
    return f"{settings.SITE_URL}{prefix}{path}"


def unsubscribe_links(subscriber: Subscriber) -> tuple[str, str]:
    """(the page a person clicks, the API URL mail apps POST to for one-click unsubscribe)."""
    page = site_url(
        subscriber.language, f"/newsletter/unsubscribe/?token={subscriber.token}"
    )
    one_click = (
        f"{settings.API_URL}/api/newsletter/unsubscribe/?token={subscriber.token}"
    )
    return page, one_click


def _send(messages) -> None:
    with get_connection() as connection:
        connection.send_messages(messages)


def send_confirmation(subscriber: Subscriber) -> None:
    t = text(subscriber.language)
    context = {
        "t": t,
        "confirm_url": site_url(
            subscriber.language, f"/newsletter/confirm/?token={subscriber.token}"
        ),
    }
    message = EmailMultiAlternatives(
        subject=t["confirm_subject"],
        body=render_to_string("newsletter/confirm.txt", context),
        to=[subscriber.email],
    )
    message.attach_alternative(
        render_to_string("newsletter/confirm.html", context), "text/html"
    )
    _send([message])
    subscriber.confirm_sent_at = timezone.now()
    subscriber.save(update_fields=["confirm_sent_at"])


def digest_context(digest: Digest) -> dict:
    """What the digest shows: its question, story and verse, each only if it exists in its language."""
    language = digest.language
    context = {"t": text(language), "digest": digest, "site": site_url(language, "/")}
    if digest.question:
        found = TopicTranslation.objects.filter(
            topic=digest.question, language=language
        ).first()
        if found:
            context["question"] = {
                "title": found.question or found.name,
                "summary": found.summary,
                "url": site_url(language, f"/topics/{digest.question.slug}/"),
            }
    story = digest.story
    if story and story.language == language and story.status == Entry.Status.PUBLISHED:
        context["story"] = {
            "title": story.title,
            "summary": story.summary,
            "place": " · ".join(str(p) for p in (story.place, story.year) if p),
            "url": site_url(language, f"/testimonies/{story.slug}/"),
        }
    if digest.verse:
        try:
            passage = bible.passage(digest.verse, language)
        except (bible.BadReference, LookupError):
            passage = None
        if passage:
            context["verse"] = {
                "text": " ".join(v["text"] for v in passage["verses"]),
                "ref": format_ref(digest.verse, language),
            }
    return context


def format_ref(ref: str, language: str) -> str:
    """JHN.3.16-18 → "John 3:16–18" (or "Juan 3:16–18")."""
    book, chapter, first, last = bible.parse(ref)
    names = lookup.NAMES.get(language, lookup.NAMES["en"]).split("|")
    name = names[bible.BOOK_CODES.index(book)]
    # Chinese and Japanese write no space between a book and its numbers.
    sep = "" if language in ("zh", "ja") else " "
    if first is None:
        return f"{name}{sep}{chapter}"
    return f"{name}{sep}{chapter}:{first}" + (f"–{last}" if last != first else "")


def digest_subject(digest: Digest, context: dict) -> str:
    if digest.subject:
        return digest.subject
    if question := context.get("question"):
        return question["title"]
    return context["t"]["subject"]


def render_digest(digest: Digest, subscriber: Subscriber | None = None) -> dict:
    """{subject, text, html} for one subscriber (or a preview, with no unsubscribe token)."""
    context = digest_context(digest)
    page, one_click = (
        unsubscribe_links(subscriber) if subscriber else ("#unsubscribe", "")
    )
    context["unsubscribe_url"] = page
    return {
        "subject": digest_subject(digest, context),
        "text": render_to_string("newsletter/digest.txt", context),
        "html": render_to_string("newsletter/digest.html", context),
        "one_click": one_click,
    }


def send_digest(digest: Digest) -> int:
    """Send a digest to every confirmed subscriber in its language who has not had it. Returns how many."""
    already = Delivery.objects.filter(digest=digest).values("subscriber_id")
    subscribers = Subscriber.objects.filter(
        language=digest.language, status=Subscriber.Status.CONFIRMED
    ).exclude(id__in=already)
    sent = 0
    with get_connection() as connection:
        for subscriber in subscribers.iterator():
            email = render_digest(digest, subscriber)
            message = EmailMultiAlternatives(
                subject=email["subject"],
                body=email["text"],
                to=[subscriber.email],
                headers={
                    "List-Unsubscribe": f"<{email['one_click']}>",
                    "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
                },
                connection=connection,
            )
            message.attach_alternative(email["html"], "text/html")
            try:
                message.send()
            except Exception:
                log.exception(
                    "Could not send digest %s to subscriber %s",
                    digest.pk,
                    subscriber.pk,
                )
                continue
            Delivery.objects.create(digest=digest, subscriber=subscriber)
            sent += 1
    digest.status = Digest.Status.SENT
    digest.sent_at = timezone.now()
    digest.save(update_fields=["status", "sent_at"])
    return sent
