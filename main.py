import pygame

TILE_SIZE = 64
HUD_HEIGHT = 44

LEVEL_MAP = [
    "##########",
    "#P...#...#",
    "#.##.#.#.#",
    "#..#...#.#",
    "##.#####.#",
    "#..#...K.#",
    "#....###E#",
    "##########",
]

WALL_COLOR = (55, 65, 81)
FLOOR_COLOR = (30, 35, 45)
GRID_LINE_COLOR = (42, 48, 60)
PLAYER_COLOR = (59, 130, 246)
KEY_COLOR = (250, 204, 21)
EXIT_LOCKED_COLOR = (185, 28, 28)
EXIT_UNLOCKED_COLOR = (34, 197, 94)
HUD_BG_COLOR = (17, 24, 39)
TEXT_COLOR = (243, 244, 246)
SUBTEXT_COLOR = (156, 163, 175)
WIN_BANNER_COLOR = (22, 163, 74)


def parse_level(
    level_map: list[str],
) -> tuple[list[str], tuple[int, int], tuple[int, int] | None, tuple[int, int]]:
    clean_map: list[str] = []
    player_pos = (1, 1)
    key_pos: tuple[int, int] | None = None
    exit_pos = (len(level_map) - 2, len(level_map[0]) - 2)

    for r_idx, row in enumerate(level_map):
        new_row = ""
        for c_idx, tile in enumerate(row):
            if tile == "P":
                player_pos = (r_idx, c_idx)
                new_row += "."
            elif tile == "K":
                key_pos = (r_idx, c_idx)
                new_row += "."
            elif tile == "E":
                exit_pos = (r_idx, c_idx)
                new_row += "E"
            else:
                new_row += tile
        clean_map.append(new_row)

    return clean_map, player_pos, key_pos, exit_pos


def reset_game() -> tuple[list[str], tuple[int, int], tuple[int, int] | None, tuple[int, int], bool, bool]:
    clean_map, player_pos, key_pos, exit_pos = parse_level(LEVEL_MAP)
    return clean_map, player_pos, key_pos, exit_pos, False, False


def try_move(
    d_row: int,
    d_col: int,
    player_pos: tuple[int, int],
    clean_map: list[str],
    key_pos: tuple[int, int] | None,
    exit_pos: tuple[int, int],
    has_key: bool,
) -> tuple[tuple[int, int], tuple[int, int] | None, bool, bool]:
    rows = len(clean_map)
    cols = len(clean_map[0])
    next_row = player_pos[0] + d_row
    next_col = player_pos[1] + d_col

    won = False

    if 0 <= next_row < rows and 0 <= next_col < cols:
        if clean_map[next_row][next_col] != "#":
            player_pos = (next_row, next_col)

            if key_pos is not None and player_pos == key_pos:
                has_key = True
                key_pos = None

            if player_pos == exit_pos and has_key:
                won = True

    return player_pos, key_pos, has_key, won


def draw_grid(
    screen: pygame.Surface,
    level_map: list[str],
    exit_pos: tuple[int, int],
    has_key: bool,
) -> None:
    for row_index, row in enumerate(level_map):
        for col_index, tile in enumerate(row):
            x = col_index * TILE_SIZE
            y = row_index * TILE_SIZE

            if tile == "#":
                color = WALL_COLOR
            elif (row_index, col_index) == exit_pos:
                color = EXIT_UNLOCKED_COLOR if has_key else EXIT_LOCKED_COLOR
            else:
                color = FLOOR_COLOR

            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GRID_LINE_COLOR, rect, 1)


def draw_entities(
    screen: pygame.Surface,
    player_pos: tuple[int, int],
    key_pos: tuple[int, int] | None,
) -> None:
    if key_pos is not None:
        k_row, k_col = key_pos
        key_center = (
            k_col * TILE_SIZE + TILE_SIZE // 2,
            k_row * TILE_SIZE + TILE_SIZE // 2,
        )
        pygame.draw.circle(screen, KEY_COLOR, key_center, TILE_SIZE // 4)

    p_row, p_col = player_pos
    pad = TILE_SIZE // 6
    player_rect = pygame.Rect(
        p_col * TILE_SIZE + pad,
        p_row * TILE_SIZE + pad,
        TILE_SIZE - pad * 2,
        TILE_SIZE - pad * 2,
    )
    pygame.draw.rect(screen, PLAYER_COLOR, player_rect, border_radius=8)


def draw_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    board_height: int,
    has_key: bool,
    won: bool,
) -> None:
    hud_rect = pygame.Rect(0, board_height, screen.get_width(), HUD_HEIGHT)
    pygame.draw.rect(screen, HUD_BG_COLOR, hud_rect)
    pygame.draw.line(screen, GRID_LINE_COLOR, (0, board_height), (screen.get_width(), board_height), 1)

    if won:
        status_text = "Status: Escaped!"
        status_color = EXIT_UNLOCKED_COLOR
    elif has_key:
        status_text = "Key: Collected (Go to green Exit!)"
        status_color = KEY_COLOR
    else:
        status_text = "Key: Needed"
        status_color = SUBTEXT_COLOR

    left_surf = font.render(status_text, True, status_color)
    right_surf = font.render("WASD/Arrows: Move  |  R: Restart", True, SUBTEXT_COLOR)

    text_y = board_height + (HUD_HEIGHT - left_surf.get_height()) // 2
    screen.blit(left_surf, (12, text_y))
    screen.blit(right_surf, (screen.get_width() - right_surf.get_width() - 12, text_y))


def draw_victory_overlay(
    screen: pygame.Surface,
    title_font: pygame.font.Font,
    body_font: pygame.font.Font,
    board_height: int,
) -> None:
    overlay = pygame.Surface((screen.get_width(), board_height), pygame.SRCALPHA)
    overlay.fill((10, 15, 25, 180))
    screen.blit(overlay, (0, 0))

    title_surf = title_font.render("DUNGEON ESCAPED!", True, TEXT_COLOR)
    prompt_surf = body_font.render("Press R to play again", True, KEY_COLOR)

    center_x = screen.get_width() // 2
    center_y = board_height // 2

    screen.blit(title_surf, title_surf.get_rect(center=(center_x, center_y - 18)))
    screen.blit(prompt_surf, prompt_surf.get_rect(center=(center_x, center_y + 20)))


def main() -> None:
    pygame.init()
    clean_map, player_pos, key_pos, exit_pos, has_key, won = reset_game()

    rows = len(clean_map)
    cols = len(clean_map[0])
    board_height = rows * TILE_SIZE
    screen = pygame.display.set_mode((cols * TILE_SIZE, board_height + HUD_HEIGHT))
    pygame.display.set_caption("Dungeon Grid Escape")
    clock = pygame.time.Clock()

    hud_font = pygame.font.SysFont(None, 22)
    title_font = pygame.font.SysFont(None, 48)
    body_font = pygame.font.SysFont(None, 28)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    clean_map, player_pos, key_pos, exit_pos, has_key, won = reset_game()
                elif not won:
                    delta: tuple[int, int] | None = None
                    if event.key in (pygame.K_UP, pygame.K_w):
                        delta = (-1, 0)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        delta = (1, 0)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        delta = (0, -1)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        delta = (0, 1)

                    if delta is not None:
                        player_pos, key_pos, has_key, won = try_move(
                            delta[0],
                            delta[1],
                            player_pos,
                            clean_map,
                            key_pos,
                            exit_pos,
                            has_key,
                        )

        draw_grid(screen, clean_map, exit_pos, has_key)
        draw_entities(screen, player_pos, key_pos)
        if won:
            draw_victory_overlay(screen, title_font, body_font, board_height)
        draw_hud(screen, hud_font, board_height, has_key, won)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()