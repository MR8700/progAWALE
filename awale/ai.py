import random
import time


class AwaleAI:
    def __init__(self, rules):
        self.rules = rules

    def evaluate(self, state, player):
        opp = 3 - player
        score = state.scores[player] - state.scores[opp]
        own_seeds = sum(state.seeds[i] for i in self.rules.player_range(player))
        opp_seeds = sum(state.seeds[i] for i in self.rules.player_range(opp))
        return score * 4 + (own_seeds - opp_seeds)

    def score_moves(self, state, player, depth):
        def minimax(s, d, alpha, beta, maximizing):
            if d == 0 or s.game_over:
                return self.evaluate(s, player)
            cur = player if maximizing else 3 - player
            valid = self.rules.valid_moves(s, cur)
            if not valid:
                return self.evaluate(s, player)
            if maximizing:
                value = -10**9
                for m in valid:
                    ns = s.clone()
                    self.rules.apply_move(ns, cur, m)
                    value = max(value, minimax(ns, d - 1, alpha, beta, False))
                    alpha = max(alpha, value)
                    if beta <= alpha:
                        break
                return value
            value = 10**9
            for m in valid:
                ns = s.clone()
                self.rules.apply_move(ns, cur, m)
                value = min(value, minimax(ns, d - 1, alpha, beta, True))
                beta = min(beta, value)
                if beta <= alpha:
                    break
            return value

        scored = []
        for m in self.rules.valid_moves(state, player):
            ns = state.clone()
            self.rules.apply_move(ns, player, m)
            score = minimax(ns, max(1, depth) - 1, -10**9, 10**9, False)
            scored.append((score, m))
        scored.sort(reverse=True)
        return scored

    def choose_move(self, state, player, level_system, time_budget=0.22):
        moves = self.rules.valid_moves(state, player)
        if not moves:
            return None
        depth = level_system.ai_depth()
        randomness = level_system.ai_randomness()
        start = time.time()

        def timed_out():
            return (time.time() - start) >= time_budget

        def minimax(s, d, alpha, beta, maximizing):
            if timed_out() or d == 0 or s.game_over:
                return self.evaluate(s, player)
            cur = player if maximizing else 3 - player
            valid = self.rules.valid_moves(s, cur)
            if not valid:
                return self.evaluate(s, player)
            if maximizing:
                value = -10**9
                for m in valid:
                    ns = s.clone()
                    self.rules.apply_move(ns, cur, m)
                    value = max(value, minimax(ns, d - 1, alpha, beta, False))
                    alpha = max(alpha, value)
                    if beta <= alpha or timed_out():
                        break
                return value
            value = 10**9
            for m in valid:
                ns = s.clone()
                self.rules.apply_move(ns, cur, m)
                value = min(value, minimax(ns, d - 1, alpha, beta, True))
                beta = min(beta, value)
                if beta <= alpha or timed_out():
                    break
            return value

        scored = []
        for m in moves:
            ns = state.clone()
            self.rules.apply_move(ns, player, m)
            score = minimax(ns, depth - 1, -10**9, 10**9, False)
            scored.append((score, m))
            if timed_out():
                break

        scored.sort(reverse=True)
        top = scored[: max(1, int(len(scored) * (1.0 - randomness))) ]
        return random.choice(top)[1]
