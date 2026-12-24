"""Courses, presentations and reading plans, and readers' progress through them.

Reading is public and takes `?language=`; progress needs an Open Word Bible
sign-in (a Bearer token) and answers 401 without one.
"""

from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from content.links import question_for
from content.models import Entry
from content.views import _language, _published

from . import slides as slide_tools
from .models import (
    Certificate,
    Course,
    Lesson,
    LessonCompletion,
    PlanDay,
    PlanDayCompletion,
    Presentation,
    ReadingPlan,
)

SCRIPTURE_CREDIT = {
    "en": "Scripture: the Open Word Bible (public domain), openwordbible.org",
    "es": "Escritura: la Open Word Bible (dominio público), openwordbible.org",
    "pt": "Escrituras: a Open Word Bible (domínio público), openwordbible.org",
    "sw": "Maandiko: Open Word Bible (mali ya umma), openwordbible.org",
    "id": "Kitab Suci: Open Word Bible (domain publik), openwordbible.org",
    "fr": "Écritures : la Open Word Bible (domaine public), openwordbible.org",
    "hi": "पवित्रशास्त्र: ओपन वर्ड बाइबल (सार्वजनिक डोमेन), openwordbible.org",
    "zh": "经文：开放圣经（Open Word Bible，公有领域），openwordbible.org",
    "ar": "الكتاب المقدس: الكتاب المقدس المفتوح (Open Word Bible، ملكية عامة)، openwordbible.org",
    "fa": "کتاب‌مقدس: کتاب‌مقدس آزاد (Open Word Bible، مالکیت عمومی)، openwordbible.org",
    "tl": "Bibliya: Open Word Bible (pampublikong pag-aari), openwordbible.org",
    "ko": "성경: 오픈 워드 바이블(Open Word Bible, 퍼블릭 도메인), openwordbible.org",
    "ru": "Библия: Open Word Bible (общественное достояние), openwordbible.org",
    "ja": "聖書：オープン・ワード・バイブル（Open Word Bible、パブリックドメイン）、openwordbible.org",
}


def _entry(row) -> dict:
    return {
        "slug": row.slug,
        "language": row.language,
        "title": row.title,
        "summary": row.summary,
        "published_at": row.published_at,
    }


def _languages(model, slug) -> list[str]:
    return sorted(
        model.objects.filter(slug=slug, status=Entry.Status.PUBLISHED).values_list(
            "language", flat=True
        )
    )


def _one(model, request, slug):
    row = _published(model, _language(request)).filter(slug=slug).first()
    if row is None:
        raise Http404
    return row


# Courses


def _lesson_summary(lesson: Lesson) -> dict:
    return {
        "slug": lesson.slug,
        "order": lesson.order,
        "title": lesson.title,
        "summary": lesson.summary,
        "minutes": lesson.minutes,
        "has_quiz": bool(lesson.questions.all()),
        "has_video": bool(lesson.video_url),
    }


@api_view(["GET"])
def course_list(request):
    rows = _published(Course, _language(request)).prefetch_related("lessons")
    return Response(
        {
            "results": [
                {
                    **_entry(c),
                    "level": c.level,
                    "lessons": len(c.lessons.all()),
                    "minutes": sum(lesson.minutes for lesson in c.lessons.all()),
                }
                for c in rows
            ]
        }
    )


@api_view(["GET"])
def course_detail(request, slug):
    course = _one(Course, request, slug)
    lessons = course.lessons.prefetch_related("questions")
    return Response(
        {
            **_entry(course),
            "body": course.body,
            "level": course.level,
            "pass_mark": course.pass_mark,
            "passages": course.passages,
            "ochorus_links": course.ochorus_links,
            "topics": [t.slug for t in course.topics.all()],
            "lessons": [_lesson_summary(lesson) for lesson in lessons],
            "languages": _languages(Course, slug),
        }
    )


@api_view(["GET"])
def lesson_detail(request, slug, lesson):
    course = _one(Course, request, slug)
    lessons = list(course.lessons.all())
    found = next((x for x in lessons if x.slug == lesson), None)
    if found is None:
        raise Http404
    i = lessons.index(found)

    def ref(x):
        return {"slug": x.slug, "title": x.title} if x else None

    return Response(
        {
            "slug": found.slug,
            "order": found.order,
            "number": i + 1,
            "count": len(lessons),
            "title": found.title,
            "summary": found.summary,
            "body": found.body,
            "video_url": found.video_url,
            "minutes": found.minutes,
            "passages": found.passages,
            "discussion": found.discussion,
            # The right answers are not sent: the API grades the quiz.
            "questions": [
                {"prompt": q.prompt, "choices": q.choices}
                for q in found.questions.all()
            ],
            "course": {"slug": course.slug, "title": course.title},
            # The question page on the same thing, for the full answer.
            "question": question_for(found.slug, course.language),
            "previous": ref(lessons[i - 1] if i > 0 else None),
            "next": ref(lessons[i + 1] if i + 1 < len(lessons) else None),
            # A lesson exists in a language when its course does and has the same lesson slug.
            "languages": sorted(
                Lesson.objects.filter(
                    course__slug=slug,
                    course__status=Entry.Status.PUBLISHED,
                    slug=lesson,
                ).values_list("course__language", flat=True)
            ),
        }
    )


def _certificate_json(cert: Certificate) -> dict:
    return {
        "code": cert.code,
        "name": cert.name,
        "course": {
            "slug": cert.course.slug,
            "title": cert.course.title,
            "language": cert.course.language,
        },
        "issued_at": cert.issued_at,
    }


def _issue_certificate_if_done(user, course: Course) -> Certificate | None:
    total = course.lessons.count()
    done = LessonCompletion.objects.filter(user=user, lesson__course=course).count()
    if total == 0 or done < total:
        return None
    name = user.first_name or user.email.split("@")[0]
    try:
        with transaction.atomic():
            cert, _ = Certificate.objects.get_or_create(
                user=user, course=course, defaults={"name": name}
            )
    except IntegrityError:  # two requests at once
        cert = Certificate.objects.get(user=user, course=course)
    return cert


def _grade(request, course: Course, found: Lesson):
    """The quiz's results for the posted answers: (results, score, passed)."""
    questions = list(found.questions.all())
    answers = request.data.get("answers", []) if isinstance(request.data, dict) else []
    if not isinstance(answers, list):
        answers = []
    results, right = [], 0
    for i, q in enumerate(questions):
        given = answers[i] if i < len(answers) else None
        correct = isinstance(given, int) and given == q.answer
        right += correct
        results.append(
            {"correct": correct, "answer": q.answer, "explanation": q.explanation}
        )
    score = round(100 * right / len(questions)) if questions else None
    passed = score is None or score >= course.pass_mark
    return results, score, passed


class CheckThrottle(ScopedRateThrottle):
    scope = "lesson_checks"


@api_view(["POST"])
@throttle_classes([CheckThrottle])
def lesson_check(request, slug, lesson):
    """Grade the quiz without recording anything, for a reader not signed in.

    The site keeps the passed lesson on their device and, once they sign in,
    sends the same answers to lesson_complete, which grades them again and
    records them; so a lesson is never recorded without a pass.
    """
    course = _one(Course, request, slug)
    found = get_object_or_404(course.lessons, slug=lesson)
    results, score, passed = _grade(request, course, found)
    return Response(
        {
            "passed": passed,
            "score": score,
            "pass_mark": course.pass_mark,
            "results": results,
            "certificate": None,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def lesson_complete(request, slug, lesson):
    """Grade the quiz (if any) and, on a pass, record the lesson as finished.

    Body: {"answers": [index, ...]}, one chosen index per question in order.
    """
    course = _one(Course, request, slug)
    found = get_object_or_404(course.lessons, slug=lesson)
    results, score, passed = _grade(request, course, found)
    if passed:
        done, created = LessonCompletion.objects.get_or_create(
            user=request.user, lesson=found, defaults={"score": score}
        )
        if not created and score is not None and (done.score or 0) < score:
            done.score = score
            done.save(update_fields=["score"])
    cert = _issue_certificate_if_done(request.user, course) if passed else None
    return Response(
        {
            "passed": passed,
            "score": score,
            "pass_mark": course.pass_mark,
            "results": results,
            "certificate": _certificate_json(cert) if cert else None,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def course_progress(request, slug):
    course = _one(Course, request, slug)
    done = LessonCompletion.objects.filter(user=request.user, lesson__course=course)
    cert = Certificate.objects.filter(user=request.user, course=course).first()
    return Response(
        {
            "completed": sorted(done.values_list("lesson__slug", flat=True)),
            "lessons": course.lessons.count(),
            "certificate": _certificate_json(cert) if cert else None,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_learning(request):
    """Every course the reader has started in this language, with how far they are."""
    language = _language(request)
    courses = {}
    for row in LessonCompletion.objects.filter(
        user=request.user,
        lesson__course__language=language,
        lesson__course__status=Entry.Status.PUBLISHED,
    ).select_related("lesson__course"):
        courses.setdefault(row.lesson.course, 0)
        courses[row.lesson.course] += 1
    certs = {
        c.course_id: c
        for c in Certificate.objects.filter(user=request.user).select_related("course")
    }
    return Response(
        {
            "courses": [
                {
                    "slug": c.slug,
                    "title": c.title,
                    "completed": n,
                    "lessons": c.lessons.count(),
                    "certificate": certs[c.id].code if c.id in certs else None,
                }
                for c, n in courses.items()
            ]
        }
    )


@api_view(["GET"])
def certificate_detail(request, code):
    cert = get_object_or_404(
        Certificate.objects.select_related("course"), code=code.upper()
    )
    return Response(_certificate_json(cert))


# Presentations


@api_view(["GET"])
def presentation_list(request):
    rows = _published(Presentation, _language(request))
    return Response(
        {
            "results": [
                {
                    **_entry(p),
                    "audience": p.audience,
                    "slides": len(slide_tools.parse(p.body)),
                }
                for p in rows
            ]
        }
    )


@api_view(["GET"])
def presentation_detail(request, slug):
    p = _one(Presentation, request, slug)
    return Response(
        {
            **_entry(p),
            "audience": p.audience,
            "slides": slide_tools.parse(p.body),
            "passages": p.passages,
            "topics": [t.slug for t in p.topics.all()],
            "languages": _languages(Presentation, slug),
        }
    )


def presentation_pptx(request, slug):
    """The slides as a PowerPoint file (opens in PowerPoint, Keynote, Google Slides)."""
    language = request.GET.get("language", "en")
    p = (
        _published(Presentation, language).filter(slug=slug).first()
        if language in SCRIPTURE_CREDIT
        else None
    )
    if p is None:
        raise Http404
    data = slide_tools.to_pptx(
        p.title, slide_tools.parse(p.body), SCRIPTURE_CREDIT[language]
    )
    response = HttpResponse(
        data,
        content_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
    )
    response["Content-Disposition"] = f'attachment; filename="{slug}-{language}.pptx"'
    response["Cache-Control"] = "public, max-age=3600"
    return response


# Reading plans


@api_view(["GET"])
def plan_list(request):
    rows = _published(ReadingPlan, _language(request)).prefetch_related("days")
    return Response(
        {
            "results": [
                {**_entry(p), "audience": p.audience, "days": len(p.days.all())}
                for p in rows
            ]
        }
    )


@api_view(["GET"])
def plan_detail(request, slug):
    p = _one(ReadingPlan, request, slug)
    return Response(
        {
            **_entry(p),
            "body": p.body,
            "audience": p.audience,
            "days": [
                {
                    "day": d.day,
                    "title": d.title,
                    "passages": d.passages,
                    "note": d.note,
                }
                for d in p.days.all()
            ],
            "languages": _languages(ReadingPlan, slug),
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def plan_progress(request, slug):
    p = _one(ReadingPlan, request, slug)
    done = PlanDayCompletion.objects.filter(user=request.user, day__plan=p)
    return Response({"completed": sorted(done.values_list("day__day", flat=True))})


@api_view(["POST", "DELETE"])
@permission_classes([IsAuthenticated])
def plan_day_done(request, slug, day):
    """POST marks a day read; DELETE unmarks it."""
    p = _one(ReadingPlan, request, slug)
    plan_day = get_object_or_404(PlanDay, plan=p, day=day)
    if request.method == "POST":
        PlanDayCompletion.objects.get_or_create(user=request.user, day=plan_day)
    else:
        PlanDayCompletion.objects.filter(user=request.user, day=plan_day).delete()
    done = PlanDayCompletion.objects.filter(user=request.user, day__plan=p)
    return Response({"completed": sorted(done.values_list("day__day", flat=True))})
