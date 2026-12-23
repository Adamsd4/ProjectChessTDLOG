from engine.move import Move
from engine.pieces import PieceInfo
from engine.position import Position


def play(position, start, target):
    position.update_position(Move(start, target, position.board))


def test_start_position_fen(start_position):
    assert start_position.get_fen() == "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"


def test_pawn_first_move(start_position):
    assert set(start_position.get_piece_moves(4, 6)) == {(4, 5), (4, 4)}  # e2 -> e3 ou e4


def test_turn_changes_after_a_move(start_position):
    play(start_position, (4, 6), (4, 4))
    assert not start_position.white_to_move


def test_pinned_bishop_cannot_move():
    position = Position("4r1k1/8/8/8/8/8/4B3/4K3 w - - 0 1")
    assert position.get_piece_moves(4, 6) == []


def test_en_passant_removes_the_captured_pawn():
    position = Position("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1")
    play(position, (4, 3), (3, 2))  # exd6
    assert position.get_fen().startswith("4k3/8/3P4/8/8/8/8/4K3")


def test_castling_moves_the_rook():
    position = Position("4k3/8/8/8/8/8/8/R3K2R w KQ - 0 1")
    play(position, (4, 7), (6, 7))
    assert position.get_fen().startswith("4k3/8/8/8/8/8/8/R4RK1")

    position = Position("4k3/8/8/8/8/8/8/R3K2R w KQ - 0 1")
    play(position, (4, 7), (2, 7))
    assert position.get_fen().startswith("4k3/8/8/8/8/8/8/2KR3R")


def test_castling_right_is_lost_when_the_rook_moves():
    position = Position("4k3/8/8/8/8/8/8/R3K2R w KQ - 0 1")
    play(position, (7, 7), (7, 6))
    assert not position.white_castle_kingside
    assert position.white_castle_queenside


def test_no_castle_through_check():
    # La tour noire en f8 contrôle f1
    position = Position("4kr2/8/8/8/8/8/8/4K2R w K - 0 1")
    assert (6, 7) not in position.get_piece_moves(4, 7)


def test_promotion():
    position = Position("8/4P3/8/8/8/8/8/k6K w - - 0 1")
    play(position, (4, 1), (4, 0))
    assert position.get_fen().startswith("4Q3/")


def test_checkmate():
    position = Position("7k/6Q1/6K1/8/8/8/8/8 b - - 0 1")
    assert position.game_ended
    assert position.winner == PieceInfo.white


def test_stalemate():
    position = Position("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
    assert position.game_ended
    assert position.winner is None


def test_fifty_move_rule_counts_100_half_moves():
    assert not Position("4k3/8/8/8/8/8/8/R3K3 w - - 99 80").game_ended
    assert Position("4k3/8/8/8/8/8/8/R3K3 w - - 100 80").game_ended
