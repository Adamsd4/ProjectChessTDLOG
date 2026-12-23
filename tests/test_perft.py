"""Perft : compte toutes les suites de coups possibles et compare aux valeurs de référence."""
import pytest

from engine.position import CurrentState, Position

# https://www.chessprogramming.org/Perft_Results
CASES = [
    ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", [20, 400, 8902]),
    ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", [48, 2039, 97862]),
    ("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1", [14, 191, 2812]),
    ("r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1", [6, 264, 9467]),
    ("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8", [44, 1486, 62379]),
]


def perft(position, depth):
    moves = position.get_all_moves()
    if depth == 1:
        return len(moves)

    total = 0
    for move in moves:
        state = CurrentState(position)
        position.update_position(move, check_result=False)
        total += perft(position, depth - 1)
        position.restore_position(move, state)
    return total


@pytest.mark.parametrize("fen, expected", CASES)
def test_perft(fen, expected):
    for depth, count in enumerate(expected, start=1):
        assert perft(Position(fen), depth) == count
