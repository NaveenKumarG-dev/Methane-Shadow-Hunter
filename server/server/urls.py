"""No shared HTTP or admin surface during the Phase 1 evidence hold."""
from django.http import JsonResponse
from django.urls import re_path

from src.containment import resolve_policy, unavailable


def on_hold(request):
    # Do not authenticate, touch session state, look up IDs or enqueue work.
    response = JsonResponse(unavailable(resolve_policy("blocked")), status=503)
    response["Cache-Control"] = "no-store"
    return response


urlpatterns = [re_path(r"^.*$", on_hold)]
