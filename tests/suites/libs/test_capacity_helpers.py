from datetime import date

import pytest

from apps.sprints.schema.sprints.capacity import SprintCapacitySchema
from libs.constants.time_unit import TimeUnit
from libs.core.dates import get_overlap_days, get_working_days
from libs.core.estimate import format_estimate
from libs.core.percent import format_percent
from services.slack.builder.format import format_slack_progress


@pytest.mark.parametrize(("start", "end", "days"), [(9, 10, 0), (9, 11, 1), (11, 15, 5), (15, 18, 2), (15, 11, 0)])
def test_working_days_are_inclusive_and_exclude_weekends(start, end, days):
    assert get_working_days(date(2027, 1, start), date(2027, 1, end)) == days


def test_overlap_counts_only_shared_weekdays():
    vacation = date(2027, 1, 14), date(2027, 1, 18)
    sprint = date(2027, 1, 11), date(2027, 1, 15)
    assert get_overlap_days(*vacation, *sprint) == 2
    assert get_overlap_days(*sprint, *vacation) == 2
    assert get_overlap_days(*sprint, date(2027, 1, 18), date(2027, 1, 22)) == 0


@pytest.mark.parametrize(
    ("plan", "fact", "delta", "utilization"),
    [(0, 5, 5, None), (20, 0, -20, 0), (20, 12, -8, 0.6), (20, 25, 5, 1.25)],
)
def test_capacity_preserves_overload_and_undefined_utilization(plan, fact, delta, utilization):
    capacity = SprintCapacitySchema(plan=plan, fact=fact)
    assert capacity.delta == delta
    assert capacity.utilization == utilization
    assert capacity.units is TimeUnit.HOURS


@pytest.mark.parametrize(("value", "unit", "expected"), [(2, TimeUnit.DAYS, "2d"), (2.25, TimeUnit.HOURS, "2.2h")])
def test_estimate_display(value, unit, expected):
    assert format_estimate(value, unit) == expected


def test_progress_display_clamps_the_bar_and_marks_missing_capacity():
    assert format_percent(0.755) == "75%"
    assert format_slack_progress(None) == "—"
    assert format_slack_progress(-1, width=4) == "░░░░ 0%"
    assert format_slack_progress(0.5, width=4) == "▓▓░░ 50%"
    assert format_slack_progress(1.25, width=4) == "▓▓▓▓ 100%"
