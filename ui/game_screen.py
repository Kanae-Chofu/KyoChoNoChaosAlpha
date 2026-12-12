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
BUTTON_DISABLED = (65, 65, 60)
GRAY = (150, 150, 140)
GREEN = (140, 210, 130)

# 拠点の仮座標
CASTLE_POSITIONS = {
    "omi_001": (160, 220),
    "omi_002": (600, 100),
    "omi_003": (610, 260),
    "omi_004": (500, 440),
    "omi_005": (650, 580),
    "omi_006": (150, 520),
}


def run_game(state):

    castles = state.castles
    routes = state.routes

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("京兆の混沌 Alpha")
    clock = pygame.time.Clock()

    font_path = pygame.font.match_font(
        ["meiryo", "yugothic", "msgothic"]
    )

    font = pygame.font.Font(font_path, 20)
    small_font = pygame.font.Font(font_path, 16)
    title_font = pygame.font.Font(font_path, 28)

    # ボタンの配置
    agriculture_button = pygame.Rect(800, 435, 135, 45)
    commerce_button = pygame.Rect(945, 435, 135, 45)
    next_turn_button = pygame.Rect(800, 640, 280, 50)

    # 地図側では左下に配置し、既存の情報パネルと重ねない
    character_button = pygame.Rect(520, 680, 240, 45)
    back_button = pygame.Rect(850, 20, 220, 45)
    character_ids = list(state.characters)
    skill_labels = [("melee", "近戦"), ("ranged", "遠戦"),
                    ("civil", "民政"), ("control", "掌握"),
                    ("military", "軍略"), ("diplomacy", "政略")]
    character_rows = {
        cid: pygame.Rect(30, 120 + i * 42, 1040, 40)
        for i, cid in enumerate(character_ids)
    }
    showing_characters = False
    selected_character = None
    selected = None
    selected_actor = None
    resident_page = 0
    running = True

    def draw_text(text, x, y, color=WHITE,
                  large=False, small=False):

        if large:
            current_font = title_font
        elif small:
            current_font = small_font
        else:
            current_font = font

        surface = current_font.render(text, True, color)
        screen.blit(surface, (x, y))

    def draw_button(rect, text, enabled=True):

        if not enabled:
            color = BUTTON_DISABLED
            text_color = GRAY

        elif rect.collidepoint(pygame.mouse.get_pos()):
            color = BUTTON_HOVER
            text_color = GOLD

        else:
            color = BUTTON
            text_color = GOLD

        pygame.draw.rect(
            screen, color, rect, border_radius=5
        )

        pygame.draw.rect(
            screen,
            text_color,
            rect,
            width=1,
            border_radius=5
        )

        surface = font.render(text, True, text_color)

        screen.blit(
            surface,
            surface.get_rect(center=rect.center)
        )

    def resident_rows():
        residents = state.get_characters_at_castle(selected)
        return {
            cid: pygame.Rect(800 + (i % 2) * 140,
                             373 + (i // 2) * 19, 136, 19)
            for i, cid in enumerate(residents[resident_page * 4:resident_page * 4 + 4])
        }

    page_button = pygame.Rect(1010, 346, 70, 24)

    def draw_characters():
        screen.fill(BACKGROUND)
        draw_text("武将一覧 ― 近江", 30, 20, GOLD, large=True)
        draw_text(state.get_date(), 30, 60)
        draw_button(back_button, "地図に戻る")
        draw_text("武将名", 45, 90, GOLD)
        draw_text("所在拠点", 205, 90, GOLD)
        for i, (_, label) in enumerate(skill_labels):
            draw_text(label, 365 + i * 95, 90, GOLD)
        draw_text("行動状態", 950, 90, GOLD)
        for cid, rect in character_rows.items():
            character = state.characters[cid]
            pygame.draw.rect(screen, BUTTON if cid == selected_character else PANEL, rect)
            draw_text(character["name"], 45, rect.y + 7)
            castle_id = state.get_character_castle(cid)
            castle_name = castles.get(castle_id, {}).get("name", "不明")
            draw_text(castle_name, 205, rect.y + 7)
            for i, (key, _) in enumerate(skill_labels):
                draw_text(f"Lv.{character[key]}", 365 + i * 95, rect.y + 7)
            available = state.can_character_act(cid)
            draw_text("行動可能" if available else "行動済", 950, rect.y + 7, GREEN if available else GRAY, small=True)
        if selected_character is not None:
            character = state.characters[selected_character]
            draw_text(character["name"] + " の経験値", 30, 520, GOLD, large=True)
            castle_id = state.get_character_castle(selected_character)
            castle_name = castles.get(castle_id, {}).get("name", "不明")
            draw_text(f"所在拠点：{castle_name}", 30, 552, small=True)
            for i, (key, label) in enumerate(skill_labels):
                level = character[key]
                exp = state.character_exp[selected_character][key]
                detail = "MAX" if level >= state.MAX_SKILL_LEVEL else f"{exp} / {state.get_required_exp(level)} EXP"
                draw_text(f"{label}  Lv.{level}  {detail}", 45 + (i % 3) * 350, 585 + (i // 3) * 45)
        else:
            draw_text("武将を選択すると経験値を表示します", 30, 540)
        draw_text(f"武将数：{len(character_ids)}", 30, 710, small=True)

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

                    if showing_characters:
                        if back_button.collidepoint(event.pos):
                            showing_characters = False
                        else:
                            for cid, rect in character_rows.items():
                                if rect.collidepoint(event.pos):
                                    selected_character = cid
                                    break
                        continue

                    if character_button.collidepoint(event.pos):
                        showing_characters = True
                        continue

                    # ターン進行
                    if next_turn_button.collidepoint(event.pos):
                        state.advance_turn()
                        selected_actor = None
                        resident_page = 0
                        continue

                    # 所在武将のページ切替・担当者選択
                    residents = state.get_characters_at_castle(selected)
                    if len(residents) > 4 and page_button.collidepoint(event.pos):
                        resident_page = (resident_page + 1) % ((len(residents) + 3) // 4)
                        continue
                    clicked_actor = next((cid for cid, rect in resident_rows().items()
                                          if rect.collidepoint(event.pos)), None)
                    if clicked_actor is not None:
                        if (selected not in state.pending_development
                                and state.can_character_act(clicked_actor)):
                            selected_actor = clicked_actor
                        continue

                    # 農業開発
                    if agriculture_button.collidepoint(event.pos):

                        if state.can_develop(selected, "agriculture", selected_actor):
                            state.order_development(
                                selected, "agriculture", selected_actor
                            )

                        continue

                    # 商業開発
                    if commerce_button.collidepoint(event.pos):

                        if state.can_develop(selected, "commerce", selected_actor):
                            state.order_development(
                                selected, "commerce", selected_actor
                            )

                        continue

                    # 拠点選択
                    mouse_pos = pygame.Vector2(event.pos)

                    for castle_id, pos in CASTLE_POSITIONS.items():

                        if mouse_pos.distance_to(pos) <= 22:
                            if selected != castle_id:
                                selected_actor = None
                                resident_page = 0
                            selected = castle_id
                            break

        if not running:
            break

        # ========================================
        # 地図の描画
        # ========================================

        if showing_characters:
            draw_characters()
            pygame.display.flip()
            clock.tick(FPS)
            continue

        screen.fill(BACKGROUND)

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
                castle["name"], x - 35, y + 23, color
            )

            # 内政命令が予約されている拠点
            if castle_id in state.pending_development:

                pygame.draw.circle(
                    screen, GREEN, (x + 18, y - 18), 6
                )

        # ========================================
        # 右側の情報パネル
        # ========================================

        pygame.draw.rect(
            screen, PANEL, (780, 0, 320, HEIGHT)
        )

        draw_text("京兆の混沌", 800, 25, GOLD, True)
        draw_text(state.get_date(), 800, 70)
        draw_text("堺と桂川", 800, 100)

        pygame.draw.line(
            screen, ROAD, (800, 140), (1080, 140), 2
        )

        if selected is not None:

            castle = castles[selected]

            agriculture_limit = state.get_development_limit(
                selected, "agriculture"
            )

            commerce_limit = state.get_development_limit(
                selected, "commerce"
            )

            draw_text(castle["name"], 800, 165, GOLD, True)
            draw_text(f"所属国：{castle['province']}", 800, 200)

            draw_text(
                f"農業：{castle['agriculture']} / {agriculture_limit}",
                800, 230
            )

            draw_text(
                f"商業：{castle['commerce']} / {commerce_limit}",
                800, 260
            )

            draw_text(f"兵数：{castle['troops']}", 800, 290)
            draw_text(f"耐久：{castle['durability']}", 800, 320)

            residents = state.get_characters_at_castle(selected)
            draw_text(f"所在武将：{len(residents)}名", 800, 350, GOLD, small=True)
            if not residents:
                draw_text("武将なし", 800, 375, GRAY, small=True)
            else:
                for cid, rect in resident_rows().items():
                    pending_order = state.pending_development.get(selected)
                    active_actor = pending_order["character_id"] if pending_order else selected_actor
                    active = cid == active_actor
                    available = state.can_character_act(cid)
                    pygame.draw.rect(screen, BUTTON if active and available else BACKGROUND, rect, border_radius=3)
                    color = GRAY if not available else (GOLD if active else WHITE)
                    name = state.characters[cid]["name"]
                    draw_text(name, rect.x + 3, rect.y, color, small=True)
                    if not available:
                        draw_text("済", rect.right - 19, rect.y, GRAY, small=True)
                if len(residents) > 4:
                    pygame.draw.rect(screen, BUTTON, page_button, border_radius=3)
                    draw_text(f"次 {resident_page + 1}/{(len(residents) + 3) // 4}",
                              1013, 348, GOLD, small=True)

        else:

            draw_text("拠点を選択してください", 800, 180)

        # ========================================
        # 内政パネル
        # ========================================

        pygame.draw.line(
            screen, ROAD, (800, 415), (1080, 415), 2
        )

        agriculture_enabled = (
            selected is not None
            and state.can_develop(selected, "agriculture", selected_actor)
        )

        commerce_enabled = (
            selected is not None
            and state.can_develop(selected, "commerce", selected_actor)
        )

        draw_button(
            agriculture_button,
            "農業開発",
            agriculture_enabled
        )

        draw_button(
            commerce_button,
            "商業開発",
            commerce_enabled
        )

        if selected is not None:

            agriculture_amount = min(
                state.get_development_amount(
                    selected, "agriculture"
                ),
                agriculture_limit - castle["agriculture"]
            )

            commerce_amount = min(
                state.get_development_amount(
                    selected, "commerce"
                ),
                commerce_limit - castle["commerce"]
            )

            draw_text(
                f"開発量：+{agriculture_amount}",
                800, 490, GRAY, small=True
            )

            draw_text(
                f"開発量：+{commerce_amount}",
                945, 490, GRAY, small=True
            )

            pending = state.pending_development.get(selected)

            if pending is not None:
                field_name = {"agriculture": "農業", "commerce": "商業"}[pending["field"]]
                actor_name = state.characters[pending["character_id"]]["name"]
                draw_text(f"{field_name}開発を予約済み", 800, 512, GREEN, small=True)
                draw_text(f"担当：{actor_name}", 800, 535, GREEN, small=True)
            elif selected_actor is not None:
                draw_text(f"担当：{state.characters[selected_actor]['name']}",
                          800, 530, GOLD, small=True)
            else:
                message = ("武将不在：内政不可" if not residents else
                           "行動可能な武将がいません" if not any(state.can_character_act(cid) for cid in residents) else
                           "担当武将を選択してください")
                draw_text(message, 800, 530, GRAY, small=True)

        draw_text(
            f"予約拠点数：{len(state.pending_development)}",
            800, 560, WHITE, small=True
        )

        # ========================================
        # ターン進行パネル
        # ========================================

        pygame.draw.line(
            screen, ROAD, (800, 590), (1080, 590), 2
        )

        draw_text(f"現在のターン：{state.turn}", 800, 605)

        draw_button(
            next_turn_button,
            "ターン進行"
        )

        draw_text("1ターン＝1か月", 800, 705)

        draw_button(character_button, "武将一覧")

        draw_text(
            "近江プロトタイプ Ver.0.5 開発中",
            20, 710
        )

        # 画面更新
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
