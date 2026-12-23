from datetime import datetime, timedelta

import pytest

from training.card import Card


@pytest.fixture
def card():
    return Card("position", ["solution 1", "solution 2"])


@pytest.mark.parametrize("score, delay", [
    (0, timedelta(minutes=1)),
    (10, timedelta(minutes=10)),
    (20, timedelta(days=1)),
    (30, timedelta(days=2.5)),
    (40, timedelta(days=6.25)),
])
def test_score_to_delay(score, delay):
    assert Card.score_to_delay(score) == delay


@pytest.mark.parametrize("answer", ["solution 1", "solution 2"])
def test_every_solution_is_accepted(card, answer):
    success, _ = card.answer(answer)
    assert success
    assert card.score == 10


@pytest.mark.parametrize("before, after", [(0, 0), (10, 0), (20, 10), (30, 10), (60, 30), (100, 50)])
def test_wrong_answer_halves_the_score(card, before, after):
    card.score = before
    success, _ = card.answer("autre")
    assert not success
    assert card.score == after


def test_score_is_capped_at_100(card):
    card.score = 100
    card.answer("solution 1")
    assert card.score == 100


def test_next_review_date(card):
    now = datetime(2026, 12, 14, 12, 0)
    card.answer("solution 1", now=now)
    assert card.next_review == now + timedelta(minutes=10)
