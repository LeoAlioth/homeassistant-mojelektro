"""Agreed powers of 0 kW count as not set."""

from datetime import datetime

from custom_components.mojelektro.moj_elektro_api import MojElektroApi


def _record(**blocks):
    year = datetime.now().year
    return {"veljavnost": True, "datumOd": f"{year - 1}-01-01T00:00:00+01:00",
            "datumDo": f"{year + 1}-12-31T00:00:00+01:00", **blocks}


def test_zero_agreed_power_is_not_set():
    api = MojElektroApi("t", "m", None, None)
    got = api._extract_casovni_bloki([_record(casovniBlok1=0, casovniBlok2="0.0", casovniBlok3=7.2,
                                              casovniBlok4="6.1", casovniBlok5=None)])
    assert got == {"casovni_blok_1": None, "casovni_blok_2": None, "casovni_blok_3": 7.2,
                   "casovni_blok_4": 6.1, "casovni_blok_5": None}
