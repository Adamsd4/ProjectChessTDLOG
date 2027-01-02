from engine.game import Game
from engine.pieces import PieceInfo
from training.card import Card


class CardSet:
    def __init__(self, game: Game, player_color):
        self.player_color = player_color
        self.white_to_move = player_color == PieceInfo.white
        self.game = game
        self.cards = []
        
        game.handle_transpositions()
        self.create_cards(game.initial_node)

    def create_cards(self, node):
        position_id = Game.get_id_from_fen(node.position_fen)

        if not node.children:
            return
        
        white_to_move = (node.position_fen.split(" ")[1] == "w")
        if white_to_move == self.white_to_move:
            answer_nodes = [Game.get_id_from_fen(child.position_fen) for child in node.children]
            self.cards.append(Card(position_id, answer_nodes))

        for child in node.children:
            self.create_cards(child)
