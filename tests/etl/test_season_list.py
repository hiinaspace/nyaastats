from datetime import date

from whenever import Instant

from nyaastats.etl.config import seasons_through


def test_new_season_appears_on_its_first_day():
    assert seasons_through(date(2026, 12, 31))[-1].name == "Fall 2026"
    assert seasons_through(date(2027, 1, 1))[-1].name == "Winter 2027"


def test_season_bounds_are_calendar_quarters():
    seasons = seasons_through(date(2027, 1, 4))
    assert [s.name for s in seasons] == [
        "Fall 2025",
        "Winter 2026",
        "Spring 2026",
        "Summer 2026",
        "Fall 2026",
        "Winter 2027",
    ]
    assert seasons[0].start_date == Instant.from_utc(2025, 10, 1)
    assert seasons[0].end_date == Instant.from_utc(2025, 12, 31)
    assert seasons[-1].season == "WINTER"
    assert seasons[-1].end_date == Instant.from_utc(2027, 3, 31)
