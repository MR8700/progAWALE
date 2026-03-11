from .constants import PITS_PER_PLAYER, TOTAL_PITS, WIN_SCORE


class GameRules:
    def is_own_pit(self, player, pit):
        if player == 1:
            return 0 <= pit < PITS_PER_PLAYER
        return PITS_PER_PLAYER <= pit < TOTAL_PITS

    def opponent_range(self, player):
        if player == 1:
            return range(PITS_PER_PLAYER, TOTAL_PITS)
        return range(0, PITS_PER_PLAYER)

    def player_range(self, player):
        if player == 1:
            return range(0, PITS_PER_PLAYER)
        return range(PITS_PER_PLAYER, TOTAL_PITS)

    def valid_moves(self, state, player):
        return [i for i in self.player_range(player) if state.seeds[i] > 0]

    def next_pit(self, player, pos):
        if player == 1:
            if 0 <= pos < PITS_PER_PLAYER - 1:
                return pos + 1
            if pos == PITS_PER_PLAYER - 1:
                return TOTAL_PITS - 1
            if pos > PITS_PER_PLAYER:
                return pos - 1
            return 0
        if PITS_PER_PLAYER <= pos < TOTAL_PITS - 1:
            return pos + 1
        if pos == TOTAL_PITS - 1:
            return PITS_PER_PLAYER - 1
        if pos > 0:
            return pos - 1
        return PITS_PER_PLAYER

    def sow(self, state, pit, player):
        seeds = state.seeds[pit]
        state.seeds[pit] = 0
        pos = pit
        while seeds > 0:
            pos = self.next_pit(player, pos)
            if pos == pit:
                continue
            state.seeds[pos] += 1
            seeds -= 1
        return pos

    def capture(self, state, player, last_pit):
        opp = set(self.opponent_range(player))
        if last_pit not in opp:
            return 0
        capture_indices = []
        pos = last_pit
        while pos in opp and state.seeds[pos] in (2, 3):
            capture_indices.append(pos)
            pos = (pos - 1) % TOTAL_PITS
        if not capture_indices:
            return 0
        captured = sum(state.seeds[i] for i in capture_indices)
        remaining = sum(state.seeds[i] for i in opp) - captured
        if remaining == 0:
            return 0
        for i in capture_indices:
            state.seeds[i] = 0
        return captured

    def is_game_over(self, state):
        if state.scores[1] >= WIN_SCORE or state.scores[2] >= WIN_SCORE:
            return True
        if sum(state.seeds[:PITS_PER_PLAYER]) == 0:
            return True
        if sum(state.seeds[PITS_PER_PLAYER:]) == 0:
            return True
        return False

    def collect_remaining(self, state):
        p1 = sum(state.seeds[:PITS_PER_PLAYER])
        p2 = sum(state.seeds[PITS_PER_PLAYER:])
        state.scores[1] += p1
        state.scores[2] += p2
        for i in range(TOTAL_PITS):
            state.seeds[i] = 0

    def apply_move(self, state, player, pit):
        if not self.is_own_pit(player, pit):
            return None
        if state.seeds[pit] == 0:
            return None
        last = self.sow(state, pit, player)
        captured = self.capture(state, player, last)
        state.scores[player] += captured
        state.last_move = (player, pit)
        state.last_capture = captured
        state.turns += 1
        if self.is_game_over(state):
            self.collect_remaining(state)
            state.game_over = True
        state.current_player = 3 - player
        return captured
