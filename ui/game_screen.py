
import pygame

# ウィンドウ設定
WIDTH = 1100
HEIGHT = 750
FPS = 30

# 配色
BACKGROUND = (48, 58, 43)
PANEL = (35, 40, 35)
WHITE = (240, 235, 220)
GOLD = (230, 190, 90)
ROAD = (170, 150, 110)
WATER = (65, 110, 145)
BUTTON = (100, 90, 55)
BUTTON_HOVER = (130, 115, 70)

# 拠点の仮座標
CASTLE_POSITIONS = {
    "omi_001": (160, 220),  # 朽木谷
    "omi_002": (600, 100),  # 小谷城
    "omi_003": (610, 260),  # 佐和山城
    "omi_004": (500, 440),  # 観音寺城
    "omi_005": (650, 580),  # 鎌掛城
    "omi_006": (150, 520),  # 坂本
}


def run_game(state):

    # ゲーム状態からデータを取得
    castles = state.castles
    routes = state.routes

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("京兆の混沌 Alpha")
    clock = pygame.time.Clock()

    # Windowsの日本語フォント
    font_path = pygame.font.match_font(
        ["meiryo", "yugothic", "msgothic"]
    )

    font = pygame.font.Font(font_path, 20)
    title_font = pygame.font.Font(font_path, 28)

    # ターン進行ボタン
    next_turn_button = pygame.Rect(800, 640, 280, 50)

    selected = None
    running = True

    def draw_text(text, x, y, color=WHITE, large=False):
        current_font = title_font if large else font
        surface = current_font.render(text, True, color)
        screen.blit(surface, (x, y))

    while running:

        # ========================================
        # 入力処理
        # ========================================

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    # ターン進行ボタンの判定
                    if next_turn_button.collidepoint(event.pos):
                        state.advance_turn()
                        continue

                    # 拠点選択の判定
                    mouse_pos = pygame.Vector2(event.pos)

                    for castle_id, pos in CASTLE_POSITIONS.items():
                        distance = mouse_pos.distance_to(pos)

                        if distance <= 22:
                            selected = castle_id
                            break

        if not running:
            break

        # ========================================
        # 地図の描画
        # ========================================

        screen.fill(BACKGROUND)

        # 琵琶湖（仮の形状）
        lake_points = [
            (350, 120),
            (420, 130),
            (470, 200),
            (440, 280),
            (390, 350),
            (310, 430),
            (270, 520),
            (230, 570),
            (210, 530),
            (250, 420),
            (290, 340),
            (310, 250),
            (300, 180),
        ]

        pygame.draw.polygon(screen, WATER, lake_points)
        draw_text("琵琶湖", 325, 270)

        # 経路の描画
        for route in routes:

            start = CASTLE_POSITIONS[route["from_castle_id"]]
            end = CASTLE_POSITIONS[route["to_castle_id"]]

            # 琵琶湖を迂回する仮の陸路
            pair = {
                route["from_castle_id"],
                route["to_castle_id"]
            }

            if pair == {"omi_001", "omi_002"}:
                points = [start, (180, 90), (480, 65), end]

            elif pair == {"omi_006", "omi_004"}:
                points = [start, (200, 620), (380, 620), end]

            else:
                points = [start, end]

            pygame.draw.lines(
                screen, ROAD, False, points, 3
            )

        # ========================================
        # 拠点の描画
        # ========================================

        for castle_id, castle in castles.items():

            x, y = CASTLE_POSITIONS[castle_id]

            color = GOLD if castle_id == selected else WHITE

            pygame.draw.circle(
                screen, PANEL, (x, y), 19
            )

            pygame.draw.circle(
                screen, color, (x, y), 16, 3
            )

            pygame.draw.rect(
                screen, color, (x - 7, y - 7, 14, 14)
            )

            draw_text(
                castle["name"],
                x - 35,
                y + 23,
                color
            )

        # ========================================
        # 右側の情報パネル
        # ========================================

        pygame.draw.rect(
            screen, PANEL, (780, 0, 320, HEIGHT)
        )

        draw_text("京兆の混沌", 800, 25, GOLD, True)

        # 現在の年月をゲーム状態から取得
        draw_text(state.get_date(), 800, 70)

        draw_text("堺と桂川", 800, 100)

        pygame.draw.line(
            screen, ROAD, (800, 140), (1080, 140), 2
        )

        # 選択中の拠点情報
        if selected is not None:

            castle = castles[selected]

            draw_text(castle["name"], 800, 165, GOLD, True)
            draw_text(f"所属国：{castle['province']}", 800, 215)
            draw_text(f"農業：{castle['agriculture']}", 800, 260)
            draw_text(f"商業：{castle['commerce']}", 800, 300)
            draw_text(f"兵数：{castle['troops']}", 800, 340)
            draw_text(f"耐久：{castle['durability']}", 800, 380)

        else:
            draw_text("拠点を選択してください", 800, 180)

        # ========================================
        # ターン進行パネル
        # ========================================

        pygame.draw.line(
            screen, ROAD, (800, 590), (1080, 590), 2
        )

        draw_text(f"現在のターン：{state.turn}", 800, 605)

        # マウスがボタン上にある場合は色を変更
        if next_turn_button.collidepoint(pygame.mouse.get_pos()):
            button_color = BUTTON_HOVER
        else:
            button_color = BUTTON

        # ボタンの背景
        pygame.draw.rect(
            screen,
            button_color,
            next_turn_button,
            border_radius=5
        )

        # ボタンの枠線
        pygame.draw.rect(
            screen,
            GOLD,
            next_turn_button,
            width=1,
            border_radius=5
        )

        # ボタンの文字
        button_text = font.render("ターン進行", True, GOLD)

        button_text_rect = button_text.get_rect(
            center=next_turn_button.center
        )

        screen.blit(button_text, button_text_rect)

        draw_text("1ターン＝1か月", 800, 705)

        # バージョン表示
        draw_text("近江プロトタイプ Ver.0.2", 20, 710)

        # ========================================
        # 画面更新
        # ========================================

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
