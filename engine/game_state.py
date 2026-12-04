
from copy import deepcopy


class GameState:

    def __init__(self, castles, routes):
        # 初期年月
        self.year = 1527
        self.month = 1
        self.turn = 1

        # プレイ中の世界データ
        self.castles = deepcopy(castles)
        self.routes = deepcopy(routes)

    def advance_turn(self):
        self.turn += 1
        self.month += 1

        if self.month > 12:
            self.month = 1
            self.year += 1

        print(
            f"[TURN {self.turn}] "
            f"{self.year}年{self.month}月"
        )

    def get_date(self):
        return f"{self.year}年{self.month}月"
