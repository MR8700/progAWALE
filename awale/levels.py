import math


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


class LevelSystem:
    def __init__(self, storage):
        self.storage = storage
        self.unlocked_level = int(self.storage.get("unlocked_level", 1))
        self.level = int(self.storage.get("current_level", 1))
        self.games_played = int(self.storage.get("games_played", 0))

    def persist(self):
        self.storage.set("unlocked_level", self.unlocked_level)
        self.storage.set("current_level", self.level)
        self.storage.set("games_played", self.games_played)

    def set_level(self, level):
        self.level = max(1, int(level))
        self.persist()

    def level_up(self):
        self.level += 1
        self.games_played += 1
        if self.level > self.unlocked_level:
            self.unlocked_level = self.level
        self.persist()

    def unlock_next(self):
        self.unlocked_level += 1
        self.persist()

    def animation_delay_ms(self):
        return clamp(320 - (self.level * 8), 60, 320)

    def ai_depth(self):
        return 1 + int(math.log2(self.level + 1))

    def ai_randomness(self):
        return clamp(0.45 - (self.level * 0.03), 0.05, 0.45)

    def turn_time_limit(self):
        return 30.0 / (1.0 + (self.level * 0.15))

    def is_locked(self, level):
        return int(level) > self.unlocked_level

    def list_levels(self, extra_locked=4, min_count=10):
        max_level = max(self.unlocked_level + extra_locked, min_count)
        return list(range(1, max_level + 1))
