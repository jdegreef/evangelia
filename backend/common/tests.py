from io import StringIO
from unittest import mock

from django.test import SimpleTestCase

from common.management.commands.release import Command


class RebuildSiteTests(SimpleTestCase):
    def run_hook(self, env):
        out, err = StringIO(), StringIO()
        command = Command(stdout=out, stderr=err)
        with mock.patch.dict("os.environ", env, clear=False):
            command.rebuild_site()
        return out.getvalue(), err.getvalue()

    def test_without_a_hook_nothing_is_called(self):
        with mock.patch("urllib.request.urlopen") as urlopen:
            out, _ = self.run_hook({"WEB_DEPLOY_HOOK_URL": ""})
        urlopen.assert_not_called()
        self.assertIn("not set", out)

    def test_the_hook_is_posted(self):
        response = mock.MagicMock(status=200)
        response.__enter__.return_value = response
        with mock.patch("urllib.request.urlopen", return_value=response) as urlopen:
            out, _ = self.run_hook(
                {"WEB_DEPLOY_HOOK_URL": "https://api.render.com/deploy/srv-x?key=y"}
            )
        request = urlopen.call_args.args[0]
        self.assertEqual(request.method, "POST")
        self.assertEqual(request.full_url, "https://api.render.com/deploy/srv-x?key=y")
        self.assertIn("rebuild", out)

    def test_a_failing_hook_does_not_fail_the_deploy(self):
        with mock.patch("urllib.request.urlopen", side_effect=OSError("down")):
            _, err = self.run_hook(
                {"WEB_DEPLOY_HOOK_URL": "https://example.invalid/hook"}
            )
        self.assertIn("down", err)
