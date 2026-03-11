from .constants import TOTAL_PITS


class GameState:
    def __init__(self):
        self.seeds = [4] * TOTAL_PITS
        self.scores = {1: 0, 2: 0}
        self.current_player = 1
        self.last_move = None
        self.last_capture = 0
        self.turns = 0
        self.game_over = False

    def clone(self):
        s = GameState()
        s.seeds = self.seeds[:]
        s.scores = {1: self.scores[1], 2: self.scores[2]}
        s.current_player = self.current_player
        s.last_move = self.last_move
        s.last_capture = self.last_capture
        s.turns = self.turns
        s.game_over = self.game_over
        return s
