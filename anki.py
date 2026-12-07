from datetime import datetime, timedelta


class Card:
    max_score = 100
    success_bonus = 10      # Bien : score + 10
    growth = 2.5            # à partir du score 20, délai * 2.5 tous les 10 points

    def __init__(self, id_board, expected_move):
        self.id_board = id_board                 # échiquier donné (Board)
        self.expected_move = expected_move  # ((x1, y1), (x2, y2))
        self.score = 0
        self.next_review = datetime.now()

    @staticmethod
    def score_to_delay(score: int) -> timedelta:
        if score == 0:
            return timedelta(minutes=1)
        if score == 10:
            return timedelta(minutes=10)
        return timedelta(days=Card.growth ** ((score - 20) / 10))

    def answer(self, start, target, now=None):
        now = now if now is not None else datetime.now()

        success = (tuple(start), tuple(target)) == (tuple(self.expected_move[0]), tuple(self.expected_move[1]))

        if success:
            self.score = min(Card.max_score, self.score + Card.success_bonus)  # Bien
        else:
            self.score = (self.score // 20) * 10                               # Encore : /2 arrondi à la dizaine

        delay = Card.score_to_delay(self.score)
        self.next_review = now + delay

        return success, delay