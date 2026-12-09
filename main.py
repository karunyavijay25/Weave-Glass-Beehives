
import pygame
import math
import random
import sys

pygame.init()

# Window settings
WIDTH, HEIGHT = 1000, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Weave Glass Beehives")
clock = pygame.time.Clock()

# Colours
BG = (9, 19, 35)
WHITE = (245, 250, 255)
TEAL = (77, 226, 205)
GOLD = (255, 205, 92)
PINK = (255, 100, 140)
PANEL = (17, 34, 55)
GLASS = (60, 180, 210)

font = pygame.font.SysFont("arial", 22)
big_font = pygame.font.SysFont("arial", 48, bold=True)
small_font = pygame.font.SysFont("arial", 16)

# Game variables
bee_x, bee_y = 110, 345
bee_speed = 250
score = 0
lives = 3
level = 1
game_state = "menu"
game_time = 0

# Play area
chamber = pygame.Rect(55, 115, 890, 465)

# Pollen locations
pollen = []
collected = []

# Moving glass obstacles
obstacles = []

def setup_level():
    global pollen, collected, obstacles
    global bee_x, bee_y

    bee_x, bee_y = 110, 345

    if level == 1:
        pollen = [
            (245, 210),
            (500, 480),
            (760, 235)
        ]

        obstacles = [
            (330, 345, 1.1, 110),
            (610, 345, 1.4, 100)
        ]

    else:
        pollen = [
            (190, 190),
            (390, 495),
            (600, 190),
            (810, 490)
        ]

        obstacles = [
            (260, 345, 1.6, 90),
            (490, 345, 1.9, 80),
            (720, 345, 2.2, 75)
        ]

    collected = [False] * len(pollen)


def draw_text(message, font_type, color, x, y):
    image = font_type.render(message, True, color)
    screen.blit(image, (x, y))


def draw_background():
    screen.fill(BG)

    for x in range(0, WIDTH, 50):
        pygame.draw.line(
            screen, (17, 36, 52),
            (x, 0), (x, HEIGHT)
        )

    for y in range(0, HEIGHT, 50):
        pygame.draw.line(
            screen, (17, 36, 52),
            (0, y), (WIDTH, y)
        )


def draw_bee(x, y):
    # Wings
    pygame.draw.ellipse(
        screen, (220, 250, 255),
        (x-10, y-20, 13, 15)
    )

    pygame.draw.ellipse(
        screen, (220, 250, 255),
        (x+2, y-20, 13, 15)
    )

    # Bee body
    pygame.draw.ellipse(
        screen, GOLD,
        (x-14, y-10, 28, 20)
    )

    # Stripes
    pygame.draw.line(
        screen, (50, 40, 30),
        (x-5, y-9), (x-5, y+9), 4
    )

    pygame.draw.line(
        screen, (50, 40, 30),
        (x+5, y-9), (x+5, y+9), 4
    )

    # Eye
    pygame.draw.circle(
        screen, BG,
        (x+9, y-2), 2
    )


def draw_pollen():
    for i, (x, y) in enumerate(pollen):
        if not collected[i]:
            pygame.draw.circle(
                screen, GOLD, (x, y), 11, 3
            )
            pygame.draw.circle(
                screen, WHITE, (x, y), 4
            )


def draw_obstacles():
    for i, (x, y, speed, gap) in enumerate(obstacles):

        # Moving safe gap
        gap_y = y + math.sin(
            game_time * speed + i
        ) * 45

        # Top glass rail
        pygame.draw.rect(
            screen, GLASS,
            (x-11, 115, 22,
             max(0, gap_y-gap/2-115)),
            border_radius=6
        )

        # Bottom glass rail
        bottom_y = gap_y + gap/2

        pygame.draw.rect(
            screen, GLASS,
            (x-11, bottom_y, 22,
             max(0, 580-bottom_y)),
            border_radius=6
        )


def draw_hud():
    pygame.draw.rect(
        screen, PANEL,
        (30, 20, 940, 75),
        border_radius=15
    )

    draw_text(
        "WEAVE GLASS BEEHIVES",
        font, TEAL, 50, 42
    )

    draw_text(
        f"LEVEL: {level}",
        small_font, WHITE, 570, 35
    )

    draw_text(
        f"SCORE: {score}",
        font, GOLD, 690, 40
    )

    draw_text(
        f"LIVES: {lives}",
        font, PINK, 850, 40
    )


def draw_button(rect, label):
    mouse = pygame.mouse.get_pos()

    color = TEAL if rect.collidepoint(mouse) else (35, 65, 85)

    pygame.draw.rect(
        screen, color, rect,
        border_radius=12
    )

    image = font.render(label, True, BG if color == TEAL else WHITE)

    screen.blit(
        image,
        image.get_rect(center=rect.center)
    )


def reset_game():
    global score, lives, level, game_state, game_time

    score = 0
    lives = 3
    level = 1
    game_time = 0
    setup_level()
    game_state = "playing"


def draw_game():
    draw_background()
    draw_hud()

    pygame.draw.rect(
        screen, (12, 30, 48),
        chamber, border_radius=20
    )

    pygame.draw.rect(
        screen, GLASS,
        chamber, 2, border_radius=20
    )

    # Start point
    pygame.draw.circle(
        screen, TEAL, (110, 345), 25, 3
    )

    draw_text(
        "START", small_font, WHITE, 85, 385
    )

    # Destination hive
    pygame.draw.circle(
        screen, GOLD, (875, 345), 32, 3
    )

    pygame.draw.circle(
        screen, GOLD, (875, 345), 20, 2
    )

    draw_text(
        "HIVE", small_font, GOLD, 850, 390
    )

    draw_obstacles()
    draw_pollen()
    draw_bee(bee_x, bee_y)

    draw_text(
        "WASD / ARROWS: MOVE     P: PAUSE     R: RESTART",
        small_font, WHITE, 310, 610
    )


def main():
    global bee_x, bee_y
    global score, lives, level
    global game_state, game_time

    setup_level()

    running = True

    while running:

        dt = min(clock.tick(60) / 1000, 0.04)
        game_time += dt

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                    if game_state == "playing":
                        game_state = "paused"
                    elif game_state == "paused":
                        game_state = "playing"

                if event.key == pygame.K_r:
                    reset_game()

                if event.key == pygame.K_RETURN:

                    if game_state == "menu":
                        reset_game()

                    elif game_state == "levelup":
                        game_state = "playing"

                    elif game_state in ("won", "lost"):
                        reset_game()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if game_state == "menu":
                    if pygame.Rect(390, 390, 220, 55).collidepoint(event.pos):
                        reset_game()

                elif game_state == "paused":
                    if pygame.Rect(390, 380, 220, 55).collidepoint(event.pos):
                        game_state = "playing"

                    elif pygame.Rect(390, 445, 220, 50).collidepoint(event.pos):
                        reset_game()

                elif game_state in ("levelup", "won", "lost"):
                    if pygame.Rect(390, 400, 220, 55).collidepoint(event.pos):
                        if game_state == "levelup":
                            game_state = "playing"
                        else:
                            reset_game()

        if game_state == "playing":

            keys = pygame.key.get_pressed()

            dx = (
                keys[pygame.K_RIGHT] or keys[pygame.K_d]
            ) - (
                keys[pygame.K_LEFT] or keys[pygame.K_a]
            )

            dy = (
                keys[pygame.K_DOWN] or keys[pygame.K_s]
            ) - (
                keys[pygame.K_UP] or keys[pygame.K_w]
            )

            length = math.hypot(dx, dy)

            if length:
                dx /= length
                dy /= length

            bee_x += dx * bee_speed * dt
            bee_y += dy * bee_speed * dt

            bee_x = max(70, min(930, bee_x))
            bee_y = max(130, min(565, bee_y))

            # Collect pollen
            for i, (px, py) in enumerate(pollen):

                if not collected[i]:

                    if math.hypot(bee_x-px, bee_y-py) < 25:
                        collected[i] = True
                        score += 100

            # Glass collision
            for i, (x, y, speed, gap) in enumerate(obstacles):

                gap_y = y + math.sin(
                    game_time * speed + i
                ) * 45

                if abs(bee_x-x) < 19:

                    if abs(bee_y-gap_y) > gap/2 - 8:

                        lives -= 1
                        bee_x, bee_y = 110, 345

                        if lives <= 0:
                            game_state = "lost"

                        break

            # Reach hive after collecting pollen
            if all(collected):

                if math.hypot(bee_x-875, bee_y-345) < 35:

                    if level == 1:
                        level = 2
                        setup_level()
                        game_state = "levelup"

                    else:
                        game_state = "won"

        # Draw screen
        draw_game()

        # Main menu
        if game_state == "menu":

            pygame.draw.rect(
                screen, PANEL,
                (245, 165, 510, 320),
                border_radius=25
            )

            draw_text(
                "WEAVE GLASS",
                big_font, TEAL, 320, 230
            )

            draw_text(
                "Guide the bee through glass chambers",
                font, WHITE, 300, 310
            )

            draw_button(
                pygame.Rect(390, 390, 220, 55),
                "START GAME"
            )

        # Pause screen
        elif game_state == "paused":

            draw_text(
                "PAUSED",
                big_font, GOLD, 400, 245
            )

            draw_button(
                pygame.Rect(390, 380, 220, 55),
                "RESUME"
            )

            draw_button(
                pygame.Rect(390, 445, 220, 50),
                "RESTART"
            )

        # Level completion
        elif game_state == "levelup":

            draw_text(
                "LEVEL 1 COMPLETE!",
                big_font, TEAL, 270, 245
            )

            draw_button(
                pygame.Rect(390, 400, 220, 55),
                "NEXT LEVEL"
            )

        # Winning screen
        elif game_state == "won":

            draw_text(
                "HIVE COMPLETE!",
                big_font, GOLD, 280, 250
            )

            draw_text(
                f"FINAL SCORE: {score}",
                font, WHITE, 400, 320
            )

            draw_button(
                pygame.Rect(390, 400, 220, 55),
                "PLAY AGAIN"
            )

        # Losing screen
        elif game_state == "lost":

            draw_text(
                "GAME OVER!",
                big_font, PINK, 350, 250
            )

            draw_text(
                "Try again to save the hive!",
                font, WHITE, 340, 320
            )

            draw_button(
                pygame.Rect(390, 400, 220, 55),
                "TRY AGAIN"
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
