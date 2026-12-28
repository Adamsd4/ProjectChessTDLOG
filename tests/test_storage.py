import json

import pytest

from engine.notations import get_game_from_pgn, get_pgn_from_game
from openings.storage import load_game_from_json, write_game_to_json


@pytest.fixture
def path(tmp_path):
    """Fichier temporaire : les tests ne touchent jamais à openings/games.json."""
    file = tmp_path / "games.json"
    file.write_text("", encoding="utf-8")
    return str(file)


def test_write_then_load_identity(path):
    pgns = ["1. e4 e5 2. Nf3 (2. Bc4 Nf6) 2... Nc6", "1. d4 d5"]
    for pgn in pgns:
        write_game_to_json(get_game_from_pgn(pgn), path)
    for number, pgn in enumerate(pgns):
        assert get_pgn_from_game(load_game_from_json(path, number)) == pgn


def test_games_number(path):
    write_game_to_json(get_game_from_pgn("1. e4"), path)
    write_game_to_json(get_game_from_pgn("1. d4"), path)
    with open(path, encoding="utf-8") as file:
        assert json.load(file)["games_number"] == 2


def test_unknown_game_number_gives_an_empty_game(path):
    write_game_to_json(get_game_from_pgn("1. e4"), path)
    assert load_game_from_json(path, 5).initial_node.children == []
