from engine.board import BoardInfo
from engine.game import Game, Node
from engine.move import Move
from engine.pieces import PieceInfo
from engine.position import Position


def get_move_from_notation(position: Position, algebraic_move: str):
    algebraic_move = algebraic_move.replace("+", "")
    algebraic_move = algebraic_move.replace("#", "")
    algebraic_move = algebraic_move.replace("x", "")
    algebraic_move = algebraic_move.replace("-", "")

    all_moves = position.get_all_moves()
    
    for move in all_moves:
        piece = position.board[move.start_pos[0]][move.start_pos[1]]

        if algebraic_move == "00" or algebraic_move == "OO":
            if move.castle and move.start_pos[0] - move.target_pos[0] == -2:
                return move
        elif algebraic_move == "000" or algebraic_move == "OOO":
            if move.castle and move.start_pos[0] - move.target_pos[0] == 2:
                return move
        elif algebraic_move[0] in BoardInfo.string_column:
            if PieceInfo.get_type(piece) != PieceInfo.pawn:
                continue

            if BoardInfo.symbol_to_column(algebraic_move[0]) == move.start_pos[0]:
                if "=" in algebraic_move:
                    if move.target_pos[1] == 0 or move.target_pos[1] == 7:
                        if len(algebraic_move) == 5: # exd6=Q -> ed6=Q  # noqa: SIM102
                            if BoardInfo.symbol_to_column(algebraic_move[1]) != move.target_pos[0]:
                                continue
                        promotion_char = algebraic_move[-1]
                        if move.promotion != PieceInfo.symbol_to_type(promotion_char.upper()):
                            continue

                        return move
                else:
                    target_x = BoardInfo.symbol_to_column(algebraic_move[-2])
                    target_y = BoardInfo.symbol_to_row(algebraic_move[-1])
                    if target_x != move.target_pos[0] or target_y != move.target_pos[1]:
                        continue
                    return move
        else:
            move_piece_char = algebraic_move[0]
            if PieceInfo.get_type(piece) != PieceInfo.symbol_to_type(move_piece_char):
                continue

            if len(algebraic_move) == 4:
                if algebraic_move[1] in BoardInfo.string_column:
                    if BoardInfo.symbol_to_column(algebraic_move[1]) != move.start_pos[0]:
                        continue
                else:
                    if BoardInfo.symbol_to_row(algebraic_move[1]) != move.start_pos[1]:
                        continue

            if len(algebraic_move) == 5:  # noqa: SIM102
                if BoardInfo.symbol_to_column(algebraic_move[1]) != move.start_pos[0] or BoardInfo.symbol_to_row(algebraic_move[2]) != move.start_pos[1]:
                    continue

            target_x = BoardInfo.symbol_to_column(algebraic_move[-2])
            target_y = BoardInfo.symbol_to_row(algebraic_move[-1])
            if target_x != move.target_pos[0] or target_y != move.target_pos[1]:
                continue
            return move

    return None


def get_notation_from_move(position: Position, move: Move):
    algebraic_move = ""
    piece = position.board[move.start_pos[0]][move.start_pos[1]]

    if move.castle:
        if move.start_pos[0] - move.target_pos[0] == 2:
            return "O-O-O"
        elif move.start_pos[0] - move.target_pos[0] == -2:
            return "O-O"

    if PieceInfo.get_type(piece) != PieceInfo.pawn:
        algebraic_move += PieceInfo.get_symbol(piece).upper()

    # Rajouter move ambigue
    if PieceInfo.get_type(piece) != PieceInfo.pawn and PieceInfo.get_type(piece) != PieceInfo.king:
        ambiguity = False
        same_col = False
        same_row = False
        all_moves = position.get_all_moves()

        for possible_move in all_moves:
            if possible_move.start_pos == move.start_pos:
                continue
            if possible_move.target_pos != move.target_pos:
                continue
            if PieceInfo.get_type(position.board[possible_move.start_pos[0]][possible_move.start_pos[1]]) != PieceInfo.get_type(piece):
                continue

            ambiguity = True
            if possible_move.start_pos[0] == move.start_pos[0]:
                same_col = True
            if possible_move.start_pos[1] == move.start_pos[1]:
                same_row = True

        if ambiguity and same_row and same_col:
            algebraic_move += BoardInfo.column_to_symbol(move.start_pos[0]) + BoardInfo.row_to_symbol(move.start_pos[1])
        elif ambiguity and same_col:
            algebraic_move += BoardInfo.row_to_symbol(move.start_pos[1])
        elif ambiguity:
            algebraic_move += BoardInfo.column_to_symbol(move.start_pos[0])

    if position.board[move.target_pos[0]][move.target_pos[1]] != PieceInfo.empty or move.en_passant:
            if PieceInfo.get_type(piece) == PieceInfo.pawn:
                algebraic_move += BoardInfo.column_to_symbol(move.start_pos[0])
            algebraic_move += "x"

    algebraic_move += BoardInfo.column_to_symbol(move.target_pos[0]) + BoardInfo.row_to_symbol(move.target_pos[1])

    if move.promotion != PieceInfo.empty:
        algebraic_move += "=" + PieceInfo.get_symbol(move.promotion).upper()

    # Rajouter echec (mat)

    return algebraic_move


def get_game_from_pgn(pgn: str):
    game = Game()

    # process le pgn pour avoir une liste de coups
    pgn = pgn.split(" ")
    processed_pgn = []
    for move in pgn:
        if "(" in move:
            processed_pgn.append("(")
            continue
        elif "." in move:
            continue
        elif ")" in move:
            processed_pgn.append(move[:-1])
            processed_pgn.append(")")   
            continue
        processed_pgn.append(move)

    backtrack_count = []
    for move_notation in processed_pgn:
        if move_notation == "(":
            game.load_node(game.current_node.parent)
            backtrack_count.append(0)

        elif move_notation == ")":
            for _ in range(backtrack_count[-1]):
                game.load_node(game.current_node.parent)
            game.load_node(game.current_node.children[0])
            backtrack_count.pop()

        else:
            move = get_move_from_notation(game.position, move_notation)
            game.store_move(move)
            if backtrack_count:
                backtrack_count[-1] += 1

    game.load_initial_node()
    return game


def get_move_string(node: Node, is_subsequence_start: bool=False):
    move_str = ""
    position = Position(node.position_fen)
    if not position.white_to_move:
        move_str += f"{position.nb_moves}. "
    if is_subsequence_start and position.white_to_move:
        move_str += f"{position.nb_moves}... "
    move_str += get_notation_from_move(Position(node.parent.position_fen), node.previous_move)
    return move_str

def dfs_pgn(current_node: Node, is_subsequence: bool):
    if not current_node.children:
        return ")" if is_subsequence else ""
    if len(current_node.children) == 1:
        move_string = " " + get_move_string(current_node.children[0])
        return move_string + dfs_pgn(current_node.children[0], is_subsequence)
    else:
        move_string = " " + get_move_string(current_node.children[0])

        for node in current_node.children[1:]:
            move_string += " (" + get_move_string(node, is_subsequence_start=True)
            move_string += dfs_pgn(node, True)

        return move_string + dfs_pgn(current_node.children[0], is_subsequence)

def get_pgn_from_game(game: Game):
    current_node = game.current_node
    while game.current_node.parent is not None:
        game.load_node(game.current_node.parent)
    pgn = dfs_pgn(game.current_node, False)[1:]
    game.load_node(current_node)
    return pgn


