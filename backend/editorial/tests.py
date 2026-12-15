from django.test import SimpleTestCase

from editorial import translations


class TranslationCoverageTests(SimpleTestCase):
    def test_every_english_seed_is_translated_or_listed_as_pending(self):
        missing = set(translations.missing())
        unlisted = sorted(missing - translations.pending())
        self.assertEqual(
            unlisted,
            [],
            "New English content needs its translations, or a line in "
            "editorial/translations_pending.txt (manage.py translation_status).",
        )

    def test_pending_list_only_names_missing_translations(self):
        done = sorted(translations.pending() - set(translations.missing()))
        self.assertEqual(
            done, [], "Translated: remove these from translations_pending.txt."
        )
