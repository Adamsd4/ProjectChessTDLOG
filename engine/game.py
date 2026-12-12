from engine.board import BoardInfo
from engine.move import Move
from engine.pieces import PieceInfo
from engine.position import Position


class Game:
    def __init__(self, fen=BoardInfo.start_pos_fen):
        self.position = Position(fen)
        self.initial_node = Node(None, fen)
        self.current_node = self.initial_node
        self.position_table = {self.get_id_from_fen(fen): [self.initial_node]}
    
    def get_id_from_fen(self, fen):
        return "".join(fen.split(" ")[0:4])
    
    @property
    def board(self):
        return self.position.board

    @property
    def game_ended(self):
        return self.position.game_ended

    @property
    def winner(self):
        return self.position.winner

    @property
    def last_move(self):
        move = self.current_node.previous_move
        return None if move is None else (move.start_pos, move.target_pos)
    
    @property
    def king_squares(self):
        """((x, y) du roi blanc, (x, y) du roi noir)."""
        return (self.position.search_king_color(PieceInfo.white),
                self.position.search_king_color(PieceInfo.black))

    def has_piece(self, pos):
        x, y = pos
        return PieceInfo.get_color(self.position.board[x][y]) != PieceInfo.empty
    
    def legal_moves(self, pos):
        return self.position.get_piece_moves(pos[0], pos[1])

    def play(self, start, target):
        if target not in self.legal_moves(start):
            return False
        self.store_move(Move(start, target, self.position.board))
        return True

    def go_forward(self):
        if not self.current_node.children:
            return False
        self.load_node(self.current_node.children[0])
        return True

    def go_backward(self):
        if self.current_node.parent is None:
            return False
        self.load_node(self.current_node.parent)
        return True

    def cancel_annotations(self):
        self.current_node.arrows = []
        self.current_node.marks = []

    def store_move(self, move:Move):
        self.position.update_position(move)

        position_fen = self.position.get_fen()
        for child in self.current_node.children:
            if child.position_fen == position_fen:
                self.current_node = child
                return
            
        self.add_node(position_fen)
        self.current_node.previous_move = move

    def add_node(self, position_fen):
        new_node = Node(self.current_node, position_fen)
        self.current_node.children.append(new_node)
        self.current_node = new_node

        fen_id = self.get_id_from_fen(position_fen)
        if fen_id not in self.position_table:
            self.position_table[fen_id] = []
        self.position_table[fen_id].append(new_node)

    def load_node(self, node):
        self.current_node = node
        self.position = Position(node.position_fen)

    def load_initial_node(self):
        self.load_node(self.initial_node)

    def reset_game(self):
        self.position = Position(BoardInfo.start_pos_fen)
        self.initial_node = Node(None, BoardInfo.start_pos_fen)
        self.current_node = self.initial_node
        self.position_table = {self.get_id_from_fen(BoardInfo.start_pos_fen): [self.initial_node]}

class Node:
    def __init__(self, parent, position):
        self.parent = parent
        self.position_fen = position
        self.children = []
        self.previous_move = None