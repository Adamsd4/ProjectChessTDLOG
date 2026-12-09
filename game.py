from board import BoardInfo
from move import Move
from position import Position


class Game:
    def __init__(self, fen=BoardInfo.start_pos_fen):
        self.position = Position(fen)

        self.all_positions = {}
        self.current_node = Node(None, fen)

    def store_move(self, move:Move):
        self.position.update_position(move)
        self.add_node()
        self.current_node.previous_move = move

    def add_node(self):
        position_fen = self.position.get_fen()
        if position_fen in self.all_positions:
            self.current_node = self.all_positions[position_fen]
            return

        new_node = Node(self.current_node, position_fen)
        self.all_positions[position_fen] = new_node
        self.current_node.children.append(new_node)
        self.current_node = new_node

    def load_node(self, node):
        self.current_node = node
        self.position = Position(node.position)

    def reset_game(self):
        self.position = Position(BoardInfo.start_pos_fen)
        self.current_node = Node(None, BoardInfo.start_pos_fen)
        self.all_positions = {BoardInfo.start_pos_fen: self.current_node}

    def cancel_annotations(self):
        self.current_node.arrows = []
        self.current_node.marks = []

class Node:
    def __init__(self, parent, position):
        self.parent = parent
        self.position = position
        self.arrows = []
        self.marks = []
        self.children = []
        self.previous_move = None