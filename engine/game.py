from engine.board import BoardInfo
from engine.move import Move
from engine.position import Position


class Game:
    def __init__(self, fen=BoardInfo.start_pos_fen):
        self.position = Position(fen)
        self.initial_node = Node(None, fen)
        self.current_node = self.initial_node
        self.position_table = {self.get_id_from_fen(fen): [self.initial_node]}

    def get_id_from_fen(self, fen):
        return "".join(fen.split()[0:4])

    def store_move(self, move:Move):
        self.position.update_position(move)

        position_fen = self.position.get_fen()
        for child in self.current_node.children:
            if child.position == position_fen:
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
        self.position = Position(node.position)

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
        self.position = position
        self.children = []
        self.previous_move = None