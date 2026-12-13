import time

import chess

from engine.board import BoardInfo
from engine.game import Game
from engine.move import Move
from engine.notations import get_move_from_notation, get_notation_from_move
from engine.pieces import PieceInfo
from engine.position import CurrentState, Position


def get_transpose(plt):
    new_plt = [[0 for _ in range(8)] for _ in range(8)]
    for i in range(8):
        for j in range(8):
            new_plt[i][j] = plt[j][i]
    return new_plt

def draw(plt, moves = None):
    for x in range(8):
        for y in range(8):
            piece = plt[y][x]
            if moves is not None and (y, x) in moves:
                print(".", end=" ")
            else:
                print(PieceInfo.get_symbol(piece), end=" ")
        print()


def game_test_with_position():
    game_test = Game()

    while True:
        draw(game_test.position.board)

        x1 = int(input("start_pos x : "))
        y1 = int(input("start_pos y : "))
        while PieceInfo.get_color(game_test.position.board[x1][y1]) != game_test.position.move_color:
            x1 = int(input("start_pos x : "))
            y1 = int(input("start_pos y : "))

        valid_moves = game_test.position.get_piece_moves(x1, y1)

        draw(game_test.position.board, valid_moves)

        x2 = int(input("target_pos x : "))
        y2 = int(input("target_pos y : "))
        while (x2, y2) not in valid_moves:
            x2 = int(input("target_pos x : "))
            y2 = int(input("target_pos y : "))

        game_test.store_move(Move((x1, y1), (x2, y2), game_test.position.board))


def game_test_with_move_notation():
    game_test = Game("2R3R1/6b1/r6k/8/7K/2b2Q1Q/r7/7Q b - - 0 1")

    while True:
        draw(game_test.position.board)

        all_moves = game_test.position.get_all_moves()
        all_moves_notation = []
        for m in all_moves:
            all_moves_notation.append(get_notation_from_move(game_test.position, m))
        print(all_moves_notation)

        move_notation = input("move notation: ")
        move = get_move_from_notation(game_test.position, move_notation)
        while move is None:
            move_notation = input("move notation: ")
            move = get_move_from_notation(game_test.position, move_notation)

        print(get_notation_from_move(game_test.position, move))
        game_test.store_move(move)


def perft(position: Position, depth: int):
    legal_moves = position.get_all_moves()

    if depth == 0:
        return 1
    if depth == 1:
        return len(legal_moves)

    n_moves = 0
    for move in legal_moves:
        curr_state = CurrentState(position)
        position.update_position(move, check_result=False)
        n_moves += perft(position, depth - 1)
        position.restore_position(move, curr_state)

    return n_moves

def test_perft():
    positions = ["rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
                 "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -",
                 "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
                 "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",
                 "r2q1rk1/pP1p2pp/Q4n2/bbp1p3/Np6/1B3NBn/pPPP1PPP/R3K2R b KQ - 0 1",
                 "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",
                 "r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10"]
    depth_list = [5, 4, 5, 4, 4, 4, 4]

    for i in range(len(positions)):
        print(f"position {i + 1} : ")
        debut = time.perf_counter()
        position = Position(positions[i])
        print(perft(position, depth_list[i]))
        fin = time.perf_counter()

        print(f"Temps d'execution : {fin-debut}")


def divided_perft(fen: str, depth: int):
    position = Position(fen)

    totals = [0 for _ in range(depth-1)]
    for move in position.get_all_moves():
        curr_state = CurrentState(position)
        position.update_position(move)

        move_name = (BoardInfo.column_to_symbol(move.start_pos[0]) + BoardInfo.row_to_symbol(move.start_pos[1])
                     + BoardInfo.column_to_symbol(move.target_pos[0]) + BoardInfo.row_to_symbol(move.target_pos[1]))
        depth_list = []
        for i in range(1, depth):
            depth_list.append(perft(position, i))
        print(f"Move : {move_name} / depth : {depth_list}")
        for i in range(len(depth_list)):
            totals[i] += depth_list[i]

        position.restore_position(move, curr_state)
    print(f"Total : {totals}")


def perft_solution(board, depth):
    if depth == 0:
        return 1
    if depth == 1:
        return board.legal_moves.count()

    nodes = 0
    for move in board.legal_moves:
        board.push(move)
        nodes += perft_solution(board, depth - 1)
        board.pop()
    return nodes


def perft_divide_solution(fen, depth):
    board = chess.Board(fen)
    results = {}
    for move in board.legal_moves:
        move_uci = move.uci()
        board.push(move)
        count = perft_solution(board, depth - 1)
        results[move_uci] = count
        board.pop()
    return results