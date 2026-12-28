import pytest

from engine.game import Game
from engine.position import Position


@pytest.fixture
def start_position():
    return Position()


@pytest.fixture
def game():
    return Game()
