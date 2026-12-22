"""Links between the site's kinds of page, so a reader (and a search engine)
can always go on from one to the next.

Topics tie everything together: a topic page lists every question, course,
plan, article, guide and testimony tagged with it, and a question links to
the courses and articles on its topics. Where a question and a course lesson
share a slug (they answer the same thing, one as a reference answer and one
as a step in a course), each links to the other; a question also links to
the Bible-verses page of the same name ("anxiety", "grief").
"""

from apologetics.models import Question
from apologetics.models import Status as PieceStatus
from learn.models import Course, Lesson, ReadingPlan
from share.models import Resource

from .models import Entry

ON_TOPIC = 3


def _summary(row) -> dict:
    return {"slug": row.slug, "title": row.title, "summary": row.summary}


def published_questions(language):
    return Question.objects.filter(language=language, status=PieceStatus.PUBLISHED)


def _published_entries(model, language):
    return model.objects.filter(language=language, status=Entry.Status.PUBLISHED)


def topic_pieces(topic, language) -> dict:
    """Everything tagged with a topic in a language, beyond articles, guides
    and testimonies (which content.views lists itself)."""
    return {
        "questions": [
            {**_summary(q), "category": q.category}
            for q in published_questions(language).filter(topics=topic)
        ],
        "courses": [
            _summary(c)
            for c in _published_entries(Course, language).filter(topics=topic)
        ],
        "plans": [
            _summary(p)
            for p in _published_entries(ReadingPlan, language).filter(topics=topic)
        ],
    }


def lesson_for(slug, language) -> dict | None:
    """The course lesson that answers the same question as /questions/<slug>/."""
    lesson = (
        Lesson.objects.filter(
            slug=slug,
            course__language=language,
            course__status=Entry.Status.PUBLISHED,
        )
        .select_related("course")
        .first()
    )
    if lesson is None:
        return None
    return {
        "slug": lesson.slug,
        "title": lesson.title,
        "course": {"slug": lesson.course.slug, "title": lesson.course.title},
    }


def question_for(slug, language) -> dict | None:
    """The question page that answers the same thing as a lesson of that slug."""
    q = published_questions(language).filter(slug=slug).first()
    return _summary(q) if q else None


def verses_for(slug, language) -> dict | None:
    """The Bible-verses page of the same name (/verses/<slug>/)."""
    r = Resource.objects.filter(
        slug=slug,
        language=language,
        kind=Resource.Kind.VERSES,
        status=Resource.Status.PUBLISHED,
    ).first()
    return _summary(r) if r else None


def question_links(question) -> dict:
    """What a question page links on to: its topics, then the courses,
    articles and guides on them, the matching lesson and verses page."""
    from .models import Article, Guide, TopicTranslation

    language = question.language
    topics = list(question.topics.all())
    names = {
        t.topic_id: t
        for t in TopicTranslation.objects.filter(topic__in=topics, language=language)
    }

    def on_topic(model):
        if not topics:
            return []
        rows = _published_entries(model, language).filter(topics__in=topics)
        return [_summary(r) for r in rows.distinct()[:ON_TOPIC]]

    return {
        "topics": [
            {"slug": t.slug, "name": names[t.pk].name} for t in topics if t.pk in names
        ],
        "courses": on_topic(Course),
        "articles": on_topic(Article),
        "guides": on_topic(Guide),
        "lesson": lesson_for(question.slug, language),
        "verses": verses_for(question.slug, language),
    }
