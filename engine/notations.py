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


def get_element_from_tracker(tracker, elements):
    element = elements
    for index in tracker:
        element = element[index]
    return element


def process_pgn(pgn: str):
    """
    Transforme un pgn en liste de coups.
    Chaque sous variante est stockée dans une sous liste. On peut donc avoir plusieurs listes imbriquées.
    """
    pgn = pgn.split(" ")
    processed_pgn = []  # La liste finale
    stack = [processed_pgn]  # C'est une pile qui contient les sous listes dans lesquelles nous nous trouvons

    for move in pgn:
        if "(" in move:
            new_list = []
            stack[-1].append(new_list)
            stack.append(new_list)
        elif "." in move:
            continue
        elif ")" in move:
            n = move.count(")")
            stack[-1].append(move[:-n])
            for _ in range(n):
                stack.pop()
        else:
            stack[-1].append(move)

    return processed_pgn


def construct_game(move_list, game):
    for move_notation in move_list:
        if type(move_notation) == list:
            current_node = game.current_node
            game.load_node(game.current_node.parent)
            construct_game(move_notation, game)
            game.load_node(current_node)
        else:
            move = get_move_from_notation(game.position, move_notation)
            game.store_move(move)


def get_game_from_pgn(pgn):
    move_list = process_pgn(pgn)
    print(move_list)

    game = Game()
    construct_game(move_list, game)
    game.load_initial_node()

    return game


def get_move_string(node: Node, show_number_of_move: bool):
    move_str = ""
    position = Position(node.position_fen)
    if not position.white_to_move:
        move_str += f"{position.nb_moves}. "
    if show_number_of_move and position.white_to_move:
        move_str += f"{position.nb_moves-1}... "
    move_str += get_notation_from_move(Position(node.parent.position_fen), node.previous_move)
    return move_str

def construct_pgn(current_node: Node, is_subsequence: bool, subsequence_restart=False):
    if not current_node.children:
        return ")" if is_subsequence else ""
    if len(current_node.children) == 1:
        move_string = " " + get_move_string(current_node.children[0], show_number_of_move=subsequence_restart)
        return move_string + construct_pgn(current_node.children[0], is_subsequence)
    else:
        move_string = " " + get_move_string(current_node.children[0], show_number_of_move=subsequence_restart)

        for node in current_node.children[1:]:
            move_string += " (" + get_move_string(node, show_number_of_move=True)
            move_string += construct_pgn(node, True)

        return move_string + construct_pgn(current_node.children[0], is_subsequence, subsequence_restart=True)

def get_pgn_from_game(game: Game):
    current_node = game.current_node
    game.load_initial_node()
    pgn = construct_pgn(game.current_node, False)[1:]
    game.load_node(current_node)
    return pgn


