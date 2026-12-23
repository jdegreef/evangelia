from unittest import mock

from django.apps import apps
from django.conf import settings
from django.contrib.admin.sites import site
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.test import RequestFactory, TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from editorial.workflow import EDITORS, WRITERS, can_publish, ensure_groups

from . import slides
from .models import (
    Certificate,
    Course,
    Lesson,
    LessonCompletion,
    Presentation,
    QuizQuestion,
    ReadingPlan,
)
from .seeding import load

NOW = timezone.now()


def signed_in(client, email="grace@example.org", name="Grace"):
    """Sign the client in as an Open Word Bible account (its /api/me is mocked)."""
    patcher = mock.patch("accounts.authentication.requests.get")
    get = patcher.start()
    response = mock.Mock(status_code=200)
    response.json.return_value = {"email": email, "display_name": name}
    get.return_value = response
    client.credentials(HTTP_AUTHORIZATION=f"Bearer token-{email}")
    return patcher


def make_course(language="en", slug="sharing-your-faith", status="published"):
    course = Course.objects.create(
        slug=slug,
        language=language,
        title=f"Course {language}",
        body="Intro",
        status=status,
        published_at=NOW,
    )
    first = Lesson.objects.create(
        course=course, order=1, slug="why", title="Why", body="Text", minutes=10
    )
    QuizQuestion.objects.create(
        lesson=first, order=1, prompt="Q1", choices=["a", "b"], answer=1
    )
    QuizQuestion.objects.create(
        lesson=first, order=2, prompt="Q2", choices=["a", "b", "c"], answer=0
    )
    Lesson.objects.create(
        course=course, order=2, slug="how", title="How", body="Text", minutes=5
    )
    return course


def clear_starter_content():
    """Migration 0002 loads the starter drafts; most tests want a clean slate."""
    for model in (Course, Presentation, ReadingPlan):
        model.objects.all().delete()


class CourseApiTests(TestCase):
    def setUp(self):
        cache.clear()
        clear_starter_content()
        self.client = APIClient()
        self.course = make_course()
        make_course(language="es")
        make_course(slug="hidden", status="draft")

    def tearDown(self):
        mock.patch.stopall()

    def test_lists_published_courses_in_the_language(self):
        found = self.client.get("/api/learn/courses/?language=en").json()["results"]
        self.assertEqual([c["slug"] for c in found], ["sharing-your-faith"])
        self.assertEqual(found[0]["lessons"], 2)
        self.assertEqual(found[0]["minutes"], 15)

    def test_course_detail_lists_lessons_and_languages(self):
        data = self.client.get(
            "/api/learn/courses/sharing-your-faith/?language=en"
        ).json()
        self.assertEqual([x["slug"] for x in data["lessons"]], ["why", "how"])
        self.assertTrue(data["lessons"][0]["has_quiz"])
        self.assertFalse(data["lessons"][1]["has_quiz"])
        self.assertEqual(data["languages"], ["en", "es"])

    def test_drafts_are_hidden(self):
        r = self.client.get("/api/learn/courses/hidden/?language=en")
        self.assertEqual(r.status_code, 404)

    def test_lesson_hides_the_answers(self):
        data = self.client.get(
            "/api/learn/courses/sharing-your-faith/lessons/why/?language=en"
        ).json()
        self.assertEqual(data["questions"][0], {"prompt": "Q1", "choices": ["a", "b"]})
        self.assertEqual(data["next"]["slug"], "how")
        self.assertIsNone(data["previous"])
        self.assertEqual(data["number"], 1)
        self.assertEqual(data["languages"], ["en", "es"])

    def test_progress_needs_sign_in(self):
        url = "/api/learn/courses/sharing-your-faith/lessons/why/complete/?language=en"
        self.assertEqual(self.client.post(url, {"answers": [1, 0]}).status_code, 401)

    def test_checking_a_quiz_without_sign_in_records_nothing(self):
        url = "/api/learn/courses/sharing-your-faith/lessons/why/check/?language=en"
        passed = self.client.post(url, {"answers": [1, 0]}, format="json").json()
        failed = self.client.post(url, {"answers": [0, 0]}, format="json").json()
        self.assertTrue(passed["passed"])
        self.assertEqual(passed["score"], 100)
        self.assertEqual(failed["score"], 50)
        self.assertIsNone(passed["certificate"])
        self.assertEqual(LessonCompletion.objects.count(), 0)

    def test_failing_a_quiz_records_nothing(self):
        signed_in(self.client)
        r = self.client.post(
            "/api/learn/courses/sharing-your-faith/lessons/why/complete/?language=en",
            {"answers": [0, 0]},
            format="json",
        ).json()
        self.assertFalse(r["passed"])
        self.assertEqual(r["score"], 50)
        self.assertEqual(
            r["results"][0], {"correct": False, "answer": 1, "explanation": ""}
        )
        self.assertEqual(LessonCompletion.objects.count(), 0)

    def test_finishing_every_lesson_issues_a_certificate(self):
        signed_in(self.client)
        base = "/api/learn/courses/sharing-your-faith"
        first = self.client.post(
            f"{base}/lessons/why/complete/?language=en",
            {"answers": [1, 0]},
            format="json",
        ).json()
        self.assertTrue(first["passed"])
        self.assertIsNone(first["certificate"])

        last = self.client.post(
            f"{base}/lessons/how/complete/?language=en", {}, format="json"
        ).json()
        self.assertTrue(last["passed"])
        self.assertIsNone(last["score"])
        cert = last["certificate"]
        self.assertEqual(cert["name"], "Grace")
        self.assertEqual(cert["course"]["slug"], "sharing-your-faith")

        progress = self.client.get(f"{base}/progress/?language=en").json()
        self.assertEqual(progress["completed"], ["how", "why"])
        self.assertEqual(progress["certificate"]["code"], cert["code"])

        mine = self.client.get("/api/learn/me/?language=en").json()["courses"]
        self.assertEqual(mine[0]["completed"], 2)
        self.assertEqual(mine[0]["certificate"], cert["code"])

        # Anyone can check a certificate by its code, signed in or not.
        public = APIClient().get(f"/api/learn/certificates/{cert['code'].lower()}/")
        self.assertEqual(public.json()["name"], "Grace")
        self.assertEqual(Certificate.objects.count(), 1)

    def test_progress_is_per_language(self):
        signed_in(self.client)
        self.client.post(
            "/api/learn/courses/sharing-your-faith/lessons/how/complete/?language=en",
            {},
            format="json",
        )
        es = self.client.get(
            "/api/learn/courses/sharing-your-faith/progress/?language=es"
        ).json()
        self.assertEqual(es["completed"], [])


class PresentationAndPlanTests(TestCase):
    def setUp(self):
        cache.clear()
        clear_starter_content()
        self.client = APIClient()

    def tearDown(self):
        mock.patch.stopall()

    def test_slides_parse_titles_bullets_and_notes(self):
        parsed = slides.parse("## One\n- a\n- b\nNotes:\nSay hi\n---\n## Two\nText")
        self.assertEqual(
            parsed,
            [
                {"title": "One", "body": "- a\n- b", "notes": "Say hi"},
                {"title": "Two", "body": "Text", "notes": ""},
            ],
        )

    def test_presentation_downloads_as_powerpoint(self):
        Presentation.objects.create(
            slug="talk",
            language="es",
            title="Charla",
            body="## Uno\n- **a**\n  - b\nNotas:\nHola",
            status="published",
            published_at=NOW,
        )
        data = self.client.get("/api/learn/presentations/talk/?language=es").json()
        self.assertEqual(data["slides"][0]["notes"], "Hola")
        r = self.client.get("/api/learn/presentations/talk/download.pptx?language=es")
        self.assertEqual(r.status_code, 200)
        self.assertIn("talk-es.pptx", r["Content-Disposition"])
        self.assertEqual(r.content[:2], b"PK")  # a zip, as .pptx files are
        missing = "/api/learn/presentations/talk/download.pptx?language=en"
        self.assertEqual(self.client.get(missing).status_code, 404)

    def test_plan_days_and_progress(self):
        load(apps.get_model, publish=True)  # after clear_starter_content()
        data = self.client.get("/api/learn/plans/meet-jesus/?language=en").json()
        self.assertEqual(len(data["days"]), 7)
        self.assertEqual(data["days"][0]["passages"], ["JHN.1.1-18"])
        signed_in(self.client)
        url = "/api/learn/plans/meet-jesus/days/2/done/?language=en"
        self.assertEqual(self.client.post(url).json()["completed"], [2])
        progress = "/api/learn/plans/meet-jesus/progress/?language=en"
        self.assertEqual(self.client.get(progress).json()["completed"], [2])
        self.assertEqual(self.client.delete(url).json()["completed"], [])


class SeedTests(TestCase):
    def test_migrations_loaded_and_published_the_starter_content(self):
        course = Course.objects.get(slug="sharing-your-faith", language="es")
        self.assertEqual(course.status, "published")
        self.assertIsNotNone(course.published_at)
        self.assertFalse(
            ReadingPlan.objects.exclude(status="published").exists()
            or Presentation.objects.exclude(status="published").exists()
        )
        self.assertEqual(course.lessons.count(), 8)
        self.assertTrue(
            all(lesson.questions.count() >= 3 for lesson in course.lessons.all())
        )
        self.assertLessEqual(
            {
                ("first-steps", "en"),
                ("first-steps", "es"),
                ("meet-jesus", "en"),
                ("meet-jesus", "es"),
            },
            set(ReadingPlan.objects.values_list("slug", "language")),
        )
        self.assertEqual(
            set(Presentation.objects.values_list("language", flat=True)),
            set(settings.CONTENT_LANGUAGES),
        )

    def test_loading_again_changes_nothing(self):
        course = Course.objects.filter(slug="sharing-your-faith", language="en")
        course.update(title="Edited")
        self.assertEqual(load(apps.get_model), [])
        self.assertEqual(course.get().title, "Edited")

    def test_a_loaded_course_gets_discussion_questions_it_lacks(self):
        lessons = Lesson.objects.filter(
            course__slug="how-to-pray", course__language="en"
        )
        first, second = lessons[:2]
        lessons.update(discussion=[])
        lessons.filter(pk=second.pk).update(discussion=["An editor's question?"])
        load(apps.get_model)
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual(len(first.discussion), 2)
        self.assertEqual(second.discussion, ["An editor's question?"])

    def test_every_starter_quiz_answer_is_one_of_its_choices(self):
        for q in QuizQuestion.objects.all():
            q.full_clean()

    def test_lessons_share_slugs_across_languages(self):
        # A course still waiting for its Spanish (translations_pending.txt)
        # has no Spanish lessons to compare yet.
        translated = Course.objects.filter(language="es").values_list("slug", flat=True)
        en = list(
            Lesson.objects.filter(
                course__language="en", course__slug__in=list(translated)
            ).values_list("slug", flat=True)
        )
        es = list(
            Lesson.objects.filter(course__language="es").values_list("slug", flat=True)
        )
        self.assertEqual(en, es)


@override_settings(ADMIN_EMAILS=["boss@example.org"])
class EditorialTests(TestCase):
    def setUp(self):
        cache.clear()
        ensure_groups()
        clear_starter_content()
        User = get_user_model()
        self.writer = User.objects.create(
            username="w@example.org", email="w@example.org", is_staff=True
        )
        self.writer.groups.add(Group.objects.get(name=WRITERS))
        self.editor = User.objects.create(
            username="e@example.org", email="e@example.org", is_staff=True
        )
        self.editor.groups.add(Group.objects.get(name=EDITORS))

    def request(self, user):
        request = RequestFactory().post("/admin/")
        request.user = user
        request.session = {}
        request._messages = mock.Mock()
        return request

    def test_groups_get_content_permissions(self):
        self.assertTrue(self.writer.has_perm("learn.change_course"))
        self.assertTrue(self.writer.has_perm("content.add_article"))
        self.assertFalse(self.writer.has_perm("learn.delete_course"))
        self.assertTrue(self.editor.has_perm("learn.delete_course"))

    def test_only_editors_publish(self):
        self.assertFalse(can_publish(self.writer))
        self.assertTrue(can_publish(self.editor))
        boss = get_user_model().objects.create(username="b", email="boss@example.org")
        self.assertTrue(can_publish(boss))

    def test_a_writer_saving_as_published_keeps_a_draft(self):
        admin = site._registry[Course]
        course = Course(
            slug="x", language="en", title="X", body="b", status="published"
        )
        admin.save_model(self.request(self.writer), course, None, False)
        self.assertEqual(course.status, "draft")
        course.status = "published"
        admin.save_model(self.request(self.editor), course, None, True)
        self.assertEqual(course.status, "published")
        self.assertIsNotNone(course.published_at)

    def test_start_a_translation_copies_lessons_and_quiz(self):
        admin = site._registry[Course]
        source = make_course(slug="new-course")
        action = admin.get_actions(self.request(self.writer))["start_translation_es"][0]
        action(admin, self.request(self.writer), Course.objects.filter(pk=source.pk))
        copy = Course.objects.get(slug="new-course", language="es")
        self.assertEqual(copy.status, "draft")
        self.assertEqual(copy.lessons.count(), 2)
        self.assertEqual(QuizQuestion.objects.filter(lesson__course=copy).count(), 2)
        self.assertEqual(source.lessons.count(), 2)

    def test_writers_cannot_see_the_publish_action(self):
        admin = site._registry[Course]
        self.assertNotIn("publish", admin.get_actions(self.request(self.writer)))
        self.assertIn("publish", admin.get_actions(self.request(self.editor)))


@override_settings(
    OWB_API_URL="https://owb.test",
    ADMIN_EMAILS=["boss@example.org"],
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    },
)
class AdminSignInTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        mock.patch.stopall()

    def sign_in(self, email):
        get = mock.patch("accounts.authentication.requests.get").start()
        response = mock.Mock(status_code=200)
        response.json.return_value = {"email": email, "display_name": "X"}
        get.return_value = response
        return self.client.post("/api/editorial/sign-in/", {"token": f"t-{email}"})

    def test_admin_emails_get_in_as_superusers(self):
        r = self.sign_in("boss@example.org")
        self.assertRedirects(r, "/admin/", fetch_redirect_response=False)
        user = get_user_model().objects.get(email="boss@example.org")
        self.assertTrue(user.is_superuser and user.is_staff)
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_other_accounts_need_staff_status(self):
        self.assertEqual(self.sign_in("someone@example.org").status_code, 403)
        get_user_model().objects.filter(email="someone@example.org").update(
            is_staff=True
        )
        cache.clear()
        self.assertEqual(self.sign_in("someone@example.org").status_code, 302)

    def test_no_token_is_refused(self):
        r = self.client.post("/api/editorial/sign-in/", {})
        self.assertEqual(r.status_code, 401)

    def test_admin_login_page_points_to_open_word_bible(self):
        r = self.client.get("/admin/login/")
        self.assertContains(r, "/editor/")


class SearchTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_published_courses_and_lessons_are_searchable(self):
        found = APIClient().get("/api/search/?q=ambassador&language=en").json()
        paths = [r["path"] for r in found["results"]]
        self.assertIn("/courses/sharing-your-faith/why-share/", paths)
