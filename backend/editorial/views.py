"""Signing in to the Django admin with an Open Word Bible account.

Evangelia keeps no passwords, so the admin's own login form is not used.
Instead the site's /editor/ page (signed in through Open Word Bible) posts its
Open Word Bible token here in a form; this checks the token with Open Word
Bible, starts a Django session for the matching local user and sends them to
/admin/.

Who may enter: the accounts listed in ADMIN_EMAILS (made superusers here), and
any account an editor has marked "Staff status" in the admin and put in the
Writers, Translators or Editors group. Anyone appears in the admin's user list
once they have signed in to Evangelia at least once.
"""

from django.conf import settings
from django.contrib.auth import login
from django.http import HttpResponse, HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from accounts.authentication import local_user, owb_account

PAGE = """<!doctype html><meta charset="utf-8"><title>Evangelia admin</title>
<body style="font-family:system-ui;max-width:32rem;margin:4rem auto;line-height:1.5">
<h1>Evangelia admin</h1><p>{}</p><p><a href="{}">Back to Evangelia</a></p></body>"""


def _page(message: str, status: int) -> HttpResponse:
    return HttpResponse(PAGE.format(message, settings.SITE_URL + "/"), status=status)


# Exempt from CSRF: the form comes from the site's own origin, and what proves
# who is signing in is the Open Word Bible token in it, not a cookie.
@csrf_exempt
@require_POST
def admin_sign_in(request):
    token = request.POST.get("token", "")
    account = owb_account(token) if token else None
    if account is None:
        return _page("Your sign-in has expired. Sign in again on Evangelia.", 401)
    user = local_user(account)
    if user.email in settings.ADMIN_EMAILS and not (
        user.is_staff and user.is_superuser
    ):
        user.is_staff = user.is_superuser = True
        user.save(update_fields=["is_staff", "is_superuser"])
    if not (user.is_active and user.is_staff):
        return _page(
            "This account is not set up to write for Evangelia yet. "
            "Ask an editor to give it access.",
            403,
        )
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return HttpResponseRedirect("/admin/")
