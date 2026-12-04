from engine.data_loader import load_castles, load_routes
from ui.game_screen import run_game


def print_world_data(castles, routes):
    print("=== 京兆の混沌 Alpha ===")
    print("1527年1月 堺と桂川")
    print()

    print("【拠点一覧】")

    for castle in castles.values():
        print(
            f"{castle['name']} | "
            f"農業:{castle['agriculture']} "
            f"商業:{castle['commerce']} "
            f"兵数:{castle['troops']} "
            f"耐久:{castle['durability']}"
        )

    print()
    print("【経路一覧】")

    for route in routes:
        start = castles[route["from_castle_id"]]["name"]
        end = castles[route["to_castle_id"]]["name"]

        print(f"{start} ↔ {end} : {route['distance']}")

    print()
    print(f"拠点数：{len(castles)}")
    print(f"経路数：{len(routes)}")


def main():
    # 初期データの読み込み
    castles = load_castles()
    routes = load_routes()

    # コンソールに初期データを表示
    print_world_data(castles, routes)

    # ゲーム画面の起動
    print()
    print("ゲーム画面を起動します...")
    run_game(castles, routes)

    print("ゲームを終了しました。")


if __name__ == "__main__":
    main()
