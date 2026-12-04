
from copy import deepcopy


class GameState:

    # 内政バランス設定
    DEVELOPMENT_RATE = 2
    DEVELOPMENT_LIMIT = 125

    def __init__(self, castles, routes):

        self.year = 1527
        self.month = 1
        self.turn = 1

        # 初期データとプレイ中のデータ
        self.initial_castles = deepcopy(castles)
        self.castles = deepcopy(castles)
        self.routes = deepcopy(routes)

        # 予約された内政命令
        self.pending_development = {}

    def get_date(self):
        return f"{self.year}年{self.month}月"

    def get_development_limit(self, castle_id, field):

        initial_value = self.initial_castles[castle_id][field]

        return initial_value * self.DEVELOPMENT_LIMIT // 100

    def get_development_amount(self, castle_id, field):

        initial_value = self.initial_castles[castle_id][field]

        return max(
            1,
            initial_value * self.DEVELOPMENT_RATE // 100
        )

    def can_develop(self, castle_id, field):

        if castle_id not in self.castles:
            return False

        if field not in ("agriculture", "commerce"):
            return False

        if castle_id in self.pending_development:
            return False

        current = self.castles[castle_id][field]
        limit = self.get_development_limit(castle_id, field)

        return current < limit

    def order_development(self, castle_id, field):

        # 不正な命令や重複命令を拒否
        if not self.can_develop(castle_id, field):
            return False

        self.pending_development[castle_id] = field

        castle_name = self.castles[castle_id]["name"]
        field_name = {
            "agriculture": "農業",
            "commerce": "商業"
        }[field]

        print(f"[ORDER] {castle_name}：{field_name}開発")

        return True

    def process_development(self):

        for castle_id, field in self.pending_development.items():

            castle = self.castles[castle_id]

            old_value = castle[field]
            amount = self.get_development_amount(castle_id, field)
            limit = self.get_development_limit(castle_id, field)

            # 上限を超えないようにする
            new_value = min(old_value + amount, limit)

            castle[field] = new_value

            field_name = {
                "agriculture": "農業",
                "commerce": "商業"
            }[field]

            print(
                f"[DEVELOPMENT] {castle['name']} "
                f"{field_name}：{old_value} → {new_value}"
            )

        # 処理済みの命令を消去
        self.pending_development.clear()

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

        # 翌月に内政命令を実行
        self.process_development()
