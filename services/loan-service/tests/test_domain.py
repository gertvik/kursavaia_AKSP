"""Модульные тесты правил выдачи (без БД и сети)."""
from datetime import datetime, timedelta, timezone

import pytest

from app import domain
from app.domain import RuleViolation

NOW = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)
DAY = timedelta(days=1)


def test_borrow_allowed():
    domain.check_can_borrow([NOW + DAY] * 4, NOW)


def test_borrow_limit():
    with pytest.raises(RuleViolation):
        domain.check_can_borrow([NOW + DAY] * 5, NOW)


def test_borrow_blocked_by_overdue():
    with pytest.raises(RuleViolation, match="просроч"):
        domain.check_can_borrow([NOW - DAY], NOW)


def test_due_and_renew():
    assert domain.due_date(NOW) == NOW + 14 * DAY
    domain.check_can_renew(NOW + DAY, 0, 0, NOW)
    assert domain.renewed_due(NOW + DAY) == NOW + 15 * DAY


@pytest.mark.parametrize("due,renewals,queue", [
    (NOW + DAY, 1, 0),     # лимит продлений
    (NOW - DAY, 0, 0),     # срок истёк
    (NOW + DAY, 0, 2),     # книгу ждут
])
def test_renew_denied(due, renewals, queue):
    with pytest.raises(RuleViolation):
        domain.check_can_renew(due, renewals, queue, NOW)


def test_overdue_days():
    assert domain.overdue_days(NOW + DAY, NOW) == 0
    assert domain.overdue_days(NOW - 3 * DAY, NOW) == 3


def test_reserve_rules():
    domain.check_can_reserve(1, [2, 3], [4])
    with pytest.raises(RuleViolation):
        domain.check_can_reserve(2, [2], [])
    with pytest.raises(RuleViolation):
        domain.check_can_reserve(4, [], [4])
    with pytest.raises(RuleViolation):
        domain.check_can_reserve(9, [1, 2, 3], [])
