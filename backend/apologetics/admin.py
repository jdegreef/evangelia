from django.conf import settings
from django.contrib import admin, messages
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.html import format_html
from django.utils.text import slugify

from .models import Question, ReaderQuestion, Status, Study, Term


class PieceAdmin(admin.ModelAdmin):
    list_display = ["title", "slug", "language", "status", "order"]
    list_filter = ["language", "status"]
    search_fields = ["title", "slug", "summary", "body"]
    prepopulated_fields = {"slug": ["title"]}


@admin.register(Question)
class QuestionAdmin(PieceAdmin):
    list_display = [*PieceAdmin.list_display, "category", "from_reader"]
    list_filter = [*PieceAdmin.list_filter, "category", "from_reader"]
    filter_horizontal = ["topics"]


@admin.register(Study)
class StudyAdmin(PieceAdmin):
    list_display = [*PieceAdmin.list_display, "section"]
    list_filter = [*PieceAdmin.list_filter, "section"]


admin.site.register(Term, PieceAdmin)


def question_url(slug: str, language: str) -> str:
    prefix = "" if language == "en" else f"/{language}"
    return f"{settings.SITE_URL}{prefix}/questions/{slug}/"


ANSWERED_EMAIL = {
    "en": (
        "Your question has an answer",
        "Hello{name},\n\nThank you for asking Evangelia:\n\n“{question}”\n\n"
        "We have written an answer, and we hope it helps:\n{url}\n\n"
        "If it leaves you with more questions, just reply to this email.\n\n"
        "Evangelia",
    ),
    "es": (
        "Tu pregunta tiene respuesta",
        "Hola{name}:\n\nGracias por preguntar a Evangelia:\n\n“{question}”\n\n"
        "Hemos escrito una respuesta y esperamos que te ayude:\n{url}\n\n"
        "Si te deja más preguntas, responde a este correo.\n\n"
        "Evangelia",
    ),
    "pt": (
        "Sua pergunta tem resposta",
        "Olá{name},\n\nObrigado por perguntar ao Evangelia:\n\n“{question}”\n\n"
        "Escrevemos uma resposta e esperamos que ajude você:\n{url}\n\n"
        "Se ela deixar você com mais perguntas, é só responder a este e-mail.\n\n"
        "Evangelia",
    ),
    "fr": (
        "Votre question a une réponse",
        "Bonjour{name},\n\nMerci d’avoir posé votre question à Evangelia :\n\n« {question} »\n\nNous avons écrit une réponse et nous espérons qu’elle vous aidera :\n{url}\n\nSi elle vous laisse d’autres questions, répondez simplement à ce courriel.\n\nEvangelia",
    ),
    "id": (
        "Pertanyaan Anda sudah dijawab",
        'Halo{name},\n\nTerima kasih telah mengirim pertanyaan Anda ke Evangelia:\n\n"{question}"\n\nKami sudah menulis jawabannya dan berharap jawaban ini menolong Anda:\n{url}\n\nJika masih ada pertanyaan lain, cukup balas email ini.\n\nEvangelia',
    ),
    "sw": (
        "Swali lako limejibiwa",
        'Habari{name},\n\nAsante kwa kutuma swali lako kwa Evangelia:\n\n"{question}"\n\nTumeandika jibu na tunatumaini litakusaidia:\n{url}\n\nUkiwa na swali lingine, jibu barua pepe hii tu.\n\nEvangelia',
    ),
    "hi": (
        "आपके प्रश्न का उत्तर तैयार है",
        "नमस्ते{name},\n\nEvangelia से प्रश्न पूछने के लिए धन्यवाद:\n\n“{question}”\n\nहमने इसका उत्तर लिखा है, और आशा करते हैं कि यह आपकी सहायता करेगा:\n{url}\n\nयदि आपके मन में और प्रश्न हों, तो बस इस ईमेल का उत्तर दें।\n\nEvangelia",
    ),
    "zh": (
        "您的问题已有回答",
        "您好{name}，\n\n感谢您向 Evangelia 提问：\n\n“{question}”\n\n我们已经写好了回答，希望对您有帮助：\n{url}\n\n如果您还有其他问题，直接回复这封邮件即可。\n\nEvangelia",
    ),
    "ar": (
        "إجابة سؤالك جاهزة",
        "مرحبًا{name}،\n\nشكرًا لأنك طرحت سؤالك على Evangelia:\n\n«{question}»\n\nكتبنا إجابة عنه، ونرجو أن تفيدك:\n{url}\n\nإن كانت لديك أسئلة أخرى، فما عليك إلا أن ترد على هذه الرسالة.\n\nEvangelia",
    ),
    "fa": (
        "پاسخ پرسش شما آماده است",
        "سلام{name}،\n\nسپاس که پرسش خود را با Evangelia در میان گذاشتید:\n\n«{question}»\n\nپاسخی برای آن نوشته‌ایم و امیدواریم برایتان مفید باشد:\n{url}\n\nاگر پرسش دیگری دارید، کافی است به همین ایمیل پاسخ دهید.\n\nEvangelia",
    ),
    "tl": (
        "Handa na ang sagot sa iyong tanong",
        'Kumusta{name},\n\nSalamat sa pagbabahagi mo ng iyong tanong sa Evangelia:\n\n"{question}"\n\nSumulat kami ng sagot dito, at sana\'y makatulong ito sa iyo:\n{url}\n\nKung may iba ka pang tanong, sumagot ka lang sa email na ito.\n\nEvangelia',
    ),
    "ko": (
        "질문에 대한 답변이 준비되었습니다",
        '안녕하세요{name},\n\nEvangelia에 질문을 보내 주셔서 감사합니다.\n\n"{question}"\n\n이 질문에 대한 답변을 썼습니다. 도움이 되기를 바랍니다.\n{url}\n\n다른 질문이 있으시면 이 이메일에 답장해 주세요.\n\nEvangelia',
    ),
    "ru": (
        "Ответ на ваш вопрос готов",
        "Здравствуйте{name}!\n\nСпасибо, что задали свой вопрос Evangelia:\n\n«{question}»\n\nМы написали на него ответ и надеемся, что он вам поможет:\n{url}\n\nЕсли у вас есть другие вопросы, просто ответьте на это письмо.\n\nEvangelia",
    ),
    "ja": (
        "ご質問への回答ができました",
        "こんにちは{name}。\n\nEvangeliaにご質問をお寄せいただき、ありがとうございます。\n\n「{question}」\n\nこのご質問への回答を書きました。お役に立てれば幸いです。\n{url}\n\nほかにもご質問があれば、このメールに返信してください。\n\nEvangelia",
    ),
}


def unique_slug(text: str, language: str) -> str:
    base = slugify(text)[:60].strip("-") or "reader-question"
    if base in Question.RESERVED_SLUGS:
        base = f"{base}-question"
    slug, n = base, 2
    while Question.objects.filter(slug=slug, language=language).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


@admin.register(ReaderQuestion)
class ReaderQuestionAdmin(admin.ModelAdmin):
    list_display = [
        "short",
        "language",
        "status",
        "may_publish",
        "answer_link",
        "created_at",
    ]
    list_filter = ["status", "language", "may_publish"]
    list_editable = ["status"]
    search_fields = ["question", "context", "name", "email", "answer_slug"]
    readonly_fields = [
        "question",
        "context",
        "name",
        "email",
        "language",
        "may_publish",
        "notified_at",
        "created_at",
    ]
    fields = [*readonly_fields, "status", "answer_slug", "editor_notes"]
    actions = ["start_answer", "email_answer"]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Question")
    def short(self, obj):
        return obj.question[:90]

    @admin.display(description="Answer")
    def answer_link(self, obj):
        if not obj.answer_slug:
            return ""
        return format_html(
            '<a href="{}" target="_blank" rel="noopener">{}</a>',
            question_url(obj.answer_slug, obj.language),
            obj.answer_slug,
        )

    @admin.action(description="Start a draft answer in the Questions hub")
    def start_answer(self, request, queryset):
        made = 0
        for rq in queryset.filter(answer_slug=""):
            title = rq.question.strip().splitlines()[0][:200]
            question = Question.objects.create(
                slug=unique_slug(title, rq.language),
                language=rq.language,
                title=title,
                category=Question.Category.LIFE,
                short_answer="",
                from_reader=True,
                status=Status.DRAFT,
            )
            rq.answer_slug = question.slug
            rq.status = ReaderQuestion.Status.ANSWERING
            rq.save(update_fields=["answer_slug", "status"])
            made += 1
        self.message_user(
            request,
            f"{made} draft questions made (category Life: change it). Write the "
            "short answer and essay, publish, then use “Email the reader the answer”.",
            messages.SUCCESS,
        )

    @admin.action(description="Email the reader the answer")
    def email_answer(self, request, queryset):
        sent = skipped = 0
        for rq in queryset.exclude(email="").filter(notified_at__isnull=True):
            answer = rq.answer()
            if answer is None:
                skipped += 1
                continue
            subject, body = ANSWERED_EMAIL.get(rq.language, ANSWERED_EMAIL["en"])
            send_mail(
                subject,
                body.format(
                    name=f" {rq.name}" if rq.name else "",
                    question=rq.question.strip(),
                    url=question_url(answer.slug, rq.language),
                ),
                settings.DEFAULT_FROM_EMAIL,
                [rq.email],
            )
            rq.notified_at = timezone.now()
            rq.status = ReaderQuestion.Status.ANSWERED
            rq.save(update_fields=["notified_at", "status"])
            sent += 1
        level = messages.SUCCESS if not skipped else messages.WARNING
        self.message_user(
            request,
            f"{sent} emailed. {skipped} skipped: their answer is not published yet. "
            "Readers with no email, or already emailed, are left out.",
            level,
        )
