import chess

from engine.pieces import PieceInfo
from engine.position import Position

PROMOTION_LETTERS = {PieceInfo.knight: "n", PieceInfo.bishop: "b", PieceInfo.rook: "r", PieceInfo.queen: "q"}

START_FENS = [
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    # Positions où le roque, la prise en passant et la promotion sont possibles
    "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
    "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",
    "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
    "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
]


def square_name(pos):
    return "abcdefgh"[pos[0]] + str(8 - pos[1])


def move_to_uci(move):
    """Coup du moteur -> notation UCI (e2e4, ou a7a8q pour une promotion)."""
    return square_name(move.start_pos) + square_name(move.target_pos) + PROMOTION_LETTERS.get(move.promotion, "")


def play_random_game(choices, fen=START_FENS[0]):
    """
    Joue une partie au hasard : choices[i] choisit le i-ème coup parmi les coups légaux.
    Renvoie la position finale, le même échiquier dans python-chess et la liste des coups joués.
    """
    position = Position(fen)
    reference = chess.Board(fen)
    played = []

    for choice in choices:
        moves = position.get_all_moves()
        if not moves:
            break
        move = moves[choice % len(moves)]
        played.append(move)
        reference.push(chess.Move.from_uci(move_to_uci(move)))
        position.update_position(move)

    return position, reference, played
