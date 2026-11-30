"""A refused token counts as invalid only after an hour of refusals."""

from custom_components.mojelektro.moj_elektro_api import AUTH_FAILURE_GRACE, MojElektroApi


def test_auth_failure_needs_an_hour_of_refusals():
    api = MojElektroApi("t", "m", None, None)
    assert not api.auth_failure_confirmed(now=0)
    assert not api.auth_failure_confirmed(now=AUTH_FAILURE_GRACE - 1)
    assert api.auth_failure_confirmed(now=AUTH_FAILURE_GRACE)
    api._auth_refused_since = None  # what a successful response does
    assert not api.auth_failure_confirmed(now=AUTH_FAILURE_GRACE + 10)
