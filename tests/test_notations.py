import pytest

from engine.notations import (
    get_game_from_pgn,
    get_move_from_notation,
    get_notation_from_move,
    get_pgn_from_game,
    process_pgn,
)
from engine.position import Position


@pytest.mark.parametrize("fen, notation, start, target", [
    ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "Nf3", (6, 7), (5, 5)),
    ("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", "O-O", (4, 7), (6, 7)),
    ("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", "O-O-O", (4, 7), (2, 7)),
    ("4k3/8/8/8/8/8/1K6/R6R w - - 0 1", "Rad1", (0, 7), (3, 7)),        # deux tours possibles
    ("4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1", "exd5", (4, 4), (3, 3)),      # prise par un pion
    ("4k3/8/8/8/4p3/2N3N1/8/4K3 w - - 0 1", "Ncxe4", (2, 5), (4, 4)),   # prise ambiguë
    ("8/4P3/8/8/8/8/8/k6K w - - 0 1", "e8=N", (4, 1), (4, 0)),          # sous-promotion
])
def test_notation(fen, notation, start, target):
    position = Position(fen)
    move = get_move_from_notation(position, notation)
    assert (move.start_pos, move.target_pos) == (start, target)
    assert get_notation_from_move(position, move) == notation


def test_illegal_move_is_not_found(start_position):
    assert get_move_from_notation(start_position, "e5") is None


def test_process_pgn_nests_the_variations():
    assert process_pgn("1. e4 e5 (1... c5 2. Nf3 (2. c3)) 2. Nf3") == ["e4", "e5", ["c5", "Nf3", ["c3"]], "Nf3"]


@pytest.mark.parametrize("pgn", [
    "1. e4 e5 2. Nf3 Nc6 3. Bc4",
    "1. e4 e5 2. Nf3 Nc6 3. Bc4 (3. Bb5 a6) 3... Bc5",               # variante des blancs
    "1. e4 e5 (1... c5 2. Nf3) 2. Nf3 Nc6",                          # variante des noirs
    "1. e4 e5 (1... c5 2. Nf3 (2. c3 d5) 2... d6) 2. Nf3",           # variante dans une variante
    "1. e4 (1. d4 d5) (1. c4 e5) 1... e5",                           # plusieurs variantes
])
def test_pgn_identity(pgn):
    assert get_pgn_from_game(get_game_from_pgn(pgn)) == pgn


@pytest.mark.xfail(reason="À corriger dans process_pgn : pgn.split() et ignorer le résultat")
@pytest.mark.parametrize("pgn", ["1. e4 e5 2. Nf3 1-0", "1. e4 e5\n2. Nf3"])
def test_pgn_with_result_or_newline(pgn):
    assert get_pgn_from_game(get_game_from_pgn(pgn)) == "1. e4 e5 2. Nf3"
