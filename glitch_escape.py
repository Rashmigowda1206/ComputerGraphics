import pygame
import math
import random

# ============================================================
# GLITCH ESCAPE
# Computer Graphics Algorithm Based Game
#
# Algorithms:
# 1. DDA Line Drawing
# 2. Bresenham Line Drawing
# 3. Scan-Line Polygon Filling
# 4. Flood Fill
# 5. Sutherland-Hodgman Polygon Clipping
# 6. Cohen-Sutherland Line Clipping
# 7. Liang-Barsky Line Clipping
# ============================================================

pygame.init()

# ============================================================
# SCREEN
# ============================================================

WIDTH = 1100
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GLITCH ESCAPE - CG ALGORITHM GAME")

clock = pygame.time.Clock()

# ============================================================
# COLORS
# ============================================================

BLACK = (8, 8, 18)
DARK = (15, 12, 30)
WHITE = (245, 245, 255)

CYAN = (0, 240, 255)
BLUE = (50, 120, 255)

PURPLE = (180, 50, 255)
LIGHT_PURPLE = (230, 120, 255)

RED = (255, 55, 80)
DARK_RED = (150, 20, 40)

GREEN = (60, 255, 150)
YELLOW = (255, 230, 70)

GREY = (90, 90, 110)
DARK_GREY = (35, 35, 55)

# ============================================================
# FONTS
# ============================================================

FONT_SMALL = pygame.font.Font(None, 24)
FONT = pygame.font.Font(None, 30)
FONT_BIG = pygame.font.Font(None, 52)
FONT_TITLE = pygame.font.Font(None, 72)

# ============================================================
# GAME VARIABLES
# ============================================================

level = 1
score = 0
lives = 3

fragments_collected = 0
required_fragments = 3

game_over = False
level_complete = False

laser_timer = 0
message_timer = 0
message_text = ""

player_invincible = 0

# ============================================================
# 1. DDA LINE ALGORITHM
# ============================================================

def dda_line(x1, y1, x2, y2):
    points = []

    dx = x2 - x1
    dy = y2 - y1

    steps = int(max(abs(dx), abs(dy)))

    if steps == 0:
        return [(round(x1), round(y1))]

    x_inc = dx / steps
    y_inc = dy / steps

    x = x1
    y = y1

    for _ in range(steps + 1):
        points.append((round(x), round(y)))
        x += x_inc
        y += y_inc

    return points


# ============================================================
# 2. BRESENHAM LINE ALGORITHM
# ============================================================

def bresenham_line(x1, y1, x2, y2):
    points = []

    x1 = int(x1)
    y1 = int(y1)
    x2 = int(x2)
    y2 = int(y2)

    dx = abs(x2 - x1)
    dy = abs(y2 - y1)

    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1

    err = dx - dy

    while True:
        points.append((x1, y1))

        if x1 == x2 and y1 == y2:
            break

        e2 = 2 * err

        if e2 > -dy:
            err -= dy
            x1 += sx

        if e2 < dx:
            err += dx
            y1 += sy

    return points


# ============================================================
# 3. SCAN-LINE POLYGON FILL
# ============================================================

def scanline_fill(surface, polygon, color):
    if len(polygon) < 3:
        return

    min_y = max(0, int(min(p[1] for p in polygon)))
    max_y = min(HEIGHT - 1, int(max(p[1] for p in polygon)))

    for y in range(min_y, max_y + 1):

        intersections = []

        for i in range(len(polygon)):
            x1, y1 = polygon[i]
            x2, y2 = polygon[(i + 1) % len(polygon)]

            if y1 == y2:
                continue

            if min(y1, y2) <= y < max(y1, y2):

                x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)

                intersections.append(x)

        intersections.sort()

        for i in range(0, len(intersections) - 1, 2):

            x_start = int(intersections[i])
            x_end = int(intersections[i + 1])

            if x_end >= x_start:
                pygame.draw.line(
                    surface,
                    color,
                    (x_start, y),
                    (x_end, y)
                )


# ============================================================
# 4. FLOOD FILL
# ============================================================

def flood_fill(surface, start_x, start_y, fill_color, boundary_color):
    width, height = surface.get_size()

    if not (0 <= start_x < width and 0 <= start_y < height):
        return

    target_color = surface.get_at((start_x, start_y))[:3]

    if target_color == fill_color:
        return

    if target_color == boundary_color:
        return

    stack = [(start_x, start_y)]
    visited = set()

    while stack:

        x, y = stack.pop()

        if (x, y) in visited:
            continue

        if x < 0 or x >= width or y < 0 or y >= height:
            continue

        current = surface.get_at((x, y))[:3]

        if current != target_color:
            continue

        visited.add((x, y))

        surface.set_at((x, y), fill_color)

        stack.append((x + 1, y))
        stack.append((x - 1, y))
        stack.append((x, y + 1))
        stack.append((x, y - 1))

        # Prevent excessive filling
        if len(visited) > 15000:
            break


# ============================================================
# 5. SUTHERLAND-HODGMAN POLYGON CLIPPING
# ============================================================

def sutherland_hodgman_clip(polygon, rect):

    left, top, right, bottom = rect

    def inside(point, edge):

        x, y = point

        if edge == "left":
            return x >= left

        if edge == "right":
            return x <= right

        if edge == "top":
            return y >= top

        if edge == "bottom":
            return y <= bottom

    def intersection(p1, p2, edge):

        x1, y1 = p1
        x2, y2 = p2

        if edge == "left":
            x = left

            if x2 != x1:
                y = y1 + (y2 - y1) * (x - x1) / (x2 - x1)
            else:
                y = y1

            return (x, y)

        if edge == "right":
            x = right

            if x2 != x1:
                y = y1 + (y2 - y1) * (x - x1) / (x2 - x1)
            else:
                y = y1

            return (x, y)

        if edge == "top":
            y = top

            if y2 != y1:
                x = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
            else:
                x = x1

            return (x, y)

        if edge == "bottom":
            y = bottom

            if y2 != y1:
                x = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
            else:
                x = x1

            return (x, y)

    output = polygon[:]

    for edge in ["left", "right", "top", "bottom"]:

        if not output:
            break

        input_list = output
        output = []

        previous = input_list[-1]

        for current in input_list:

            current_inside = inside(current, edge)
            previous_inside = inside(previous, edge)

            if current_inside:

                if not previous_inside:
                    output.append(
                        intersection(previous, current, edge)
                    )

                output.append(current)

            elif previous_inside:

                output.append(
                    intersection(previous, current, edge)
                )

            previous = current

    return output


# ============================================================
# 6. COHEN-SUTHERLAND LINE CLIPPING
# ============================================================

INSIDE = 0
LEFT = 1
RIGHT = 2
BOTTOM = 4
TOP = 8


def compute_code(x, y, rect):

    xmin, ymin, xmax, ymax = rect

    code = INSIDE

    if x < xmin:
        code |= LEFT

    elif x > xmax:
        code |= RIGHT

    if y < ymin:
        code |= TOP

    elif y > ymax:
        code |= BOTTOM

    return code


def cohen_sutherland_clip(x1, y1, x2, y2, rect):

    xmin, ymin, xmax, ymax = rect

    code1 = compute_code(x1, y1, rect)
    code2 = compute_code(x2, y2, rect)

    while True:

        if not (code1 | code2):
            return (x1, y1, x2, y2)

        if code1 & code2:
            return None

        if code1:
            code_out = code1
        else:
            code_out = code2

        if code_out & TOP:

            if y2 != y1:
                x = x1 + (x2 - x1) * (ymin - y1) / (y2 - y1)
            else:
                x = x1

            y = ymin

        elif code_out & BOTTOM:

            if y2 != y1:
                x = x1 + (x2 - x1) * (ymax - y1) / (y2 - y1)
            else:
                x = x1

            y = ymax

        elif code_out & RIGHT:

            if x2 != x1:
                y = y1 + (y2 - y1) * (xmax - x1) / (x2 - x1)
            else:
                y = y1

            x = xmax

        else:

            if x2 != x1:
                y = y1 + (y2 - y1) * (xmin - x1) / (x2 - x1)
            else:
                y = y1

            x = xmin

        if code_out == code1:

            x1 = x
            y1 = y
            code1 = compute_code(x1, y1, rect)

        else:

            x2 = x
            y2 = y
            code2 = compute_code(x2, y2, rect)


# ============================================================
# 7. LIANG-BARSKY LINE CLIPPING
# ============================================================

def liang_barsky_clip(x1, y1, x2, y2, rect):

    xmin, ymin, xmax, ymax = rect

    dx = x2 - x1
    dy = y2 - y1

    p = [-dx, dx, -dy, dy]
    q = [
        x1 - xmin,
        xmax - x1,
        y1 - ymin,
        ymax - y1
    ]

    u1 = 0.0
    u2 = 1.0

    for pi, qi in zip(p, q):

        if pi == 0:

            if qi < 0:
                return None

        else:

            u = qi / pi

            if pi < 0:
                u1 = max(u1, u)

            else:
                u2 = min(u2, u)

            if u1 > u2:
                return None

    nx1 = x1 + u1 * dx
    ny1 = y1 + u1 * dy

    nx2 = x1 + u2 * dx
    ny2 = y1 + u2 * dy

    return (nx1, ny1, nx2, ny2)


# ============================================================
# DRAW GLOW
# ============================================================

def draw_glow_circle(surface, position, radius, color):

    x, y = int(position[0]), int(position[1])

    for r in range(radius + 18, radius, -3):

        alpha = max(
            10,
            int(80 * (radius + 18 - r) / 18)
        )

        glow = pygame.Surface(
            (r * 2 + 4, r * 2 + 4),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            glow,
            (*color, alpha),
            (r + 2, r + 2),
            r
        )

        surface.blit(
            glow,
            (x - r - 2, y - r - 2)
        )


# ============================================================
# PLAYER
# ============================================================

class Player:

    def __init__(self):

        self.x = 130
        self.y = HEIGHT // 2

        self.radius = 18
        self.speed = 5

    def reset(self):

        self.x = 130
        self.y = HEIGHT // 2

    def update(self):

        keys = pygame.key.get_pressed()

        dx = 0
        dy = 0

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= self.speed

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += self.speed

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= self.speed

        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += self.speed

        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707

        self.x += dx
        self.y += dy

        self.x = max(30, min(WIDTH - 30, self.x))
        self.y = max(100, min(HEIGHT - 30, self.y))

    def draw(self, surface):

        if player_invincible > 0:

            if (player_invincible // 8) % 2 == 0:
                return

        draw_glow_circle(
            surface,
            (self.x, self.y),
            self.radius,
            CYAN
        )

        pygame.draw.circle(
            surface,
            CYAN,
            (int(self.x), int(self.y)),
            self.radius
        )

        pygame.draw.circle(
            surface,
            WHITE,
            (int(self.x), int(self.y)),
            7
        )


# ============================================================
# DATA FRAGMENT
# ============================================================

class Fragment:

    def __init__(self, x, y):

        self.x = float(x)
        self.y = float(y)

        self.collected = False
        self.angle = random.random() * 360

    def update(self):

        self.angle += 2

    def draw(self, surface):

        if self.collected:
            return

        cx = self.x
        cy = self.y

        size = 19

        polygon = []

        for i in range(4):

            angle = math.radians(
                45 + i * 90 + self.angle * 0.15
            )

            polygon.append(
                (
                    cx + math.cos(angle) * size,
                    cy + math.sin(angle) * size
                )
            )

        # Scan-line filling algorithm
        scanline_fill(
            surface,
            polygon,
            PURPLE
        )

        pygame.draw.polygon(
            surface,
            LIGHT_PURPLE,
            polygon,
            2
        )

        pygame.draw.circle(
            surface,
            WHITE,
            (int(cx), int(cy)),
            3
        )


# ============================================================
# ENEMY
# ============================================================

class Enemy:

    def __init__(self, x, y):

        self.x = float(x)
        self.y = float(y)

        self.radius = 17

        self.speed = 1.2 + level * 0.35

        self.hit_timer = 0

    def update(self):

        global lives
        global game_over
        global player_invincible

        if self.hit_timer > 0:
            self.hit_timer -= 1

        dx = player.x - self.x
        dy = player.y - self.y

        distance = math.hypot(dx, dy)

        if distance > 0:

            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed

        # Collision with player

        distance = math.hypot(
            self.x - player.x,
            self.y - player.y
        )

        if distance < self.radius + player.radius:

            if player_invincible <= 0:

                lives -= 1

                player_invincible = 120

                player.reset()

                show_message(
                    "CORRUPTION HIT! -1 LIFE",
                    90
                )

                if lives <= 0:
                    game_over = True

    def draw(self, surface):

        # Bresenham algorithm used for glitch edges

        points = bresenham_line(
            self.x - 15,
            self.y,
            self.x + 15,
            self.y
        )

        for px, py in points:

            if 0 <= px < WIDTH and 0 <= py < HEIGHT:
                surface.set_at(
                    (px, py),
                    RED
                )

        pygame.draw.rect(
            surface,
            RED,
            (
                int(self.x - 15),
                int(self.y - 15),
                30,
                30
            ),
            2
        )

        pygame.draw.rect(
            surface,
            DARK_RED,
            (
                int(self.x - 10),
                int(self.y - 10),
                20,
                20
            )
        )

        pygame.draw.circle(
            surface,
            WHITE,
            (int(self.x - 5), int(self.y - 4)),
            3
        )

        pygame.draw.circle(
            surface,
            WHITE,
            (int(self.x + 5), int(self.y - 4)),
            3
        )


# ============================================================
# PORTAL
# ============================================================

class Portal:

    def __init__(self):

        self.x = WIDTH - 75
        self.y = HEIGHT // 2

        self.radius = 38

        self.pulse = 0

    def update(self):

        self.pulse += 0.08

    def draw(self, surface):

        pulse_radius = int(
            self.radius +
            math.sin(self.pulse) * 5
        )

        draw_glow_circle(
            surface,
            (self.x, self.y),
            pulse_radius,
            PURPLE
        )

        pygame.draw.circle(
            surface,
            PURPLE,
            (self.x, self.y),
            pulse_radius,
            3
        )

        pygame.draw.circle(
            surface,
            LIGHT_PURPLE,
            (self.x, self.y),
            20,
            3
        )

        pygame.draw.circle(
            surface,
            WHITE,
            (self.x, self.y),
            6
        )


# ============================================================
# CREATE OBJECTS
# ============================================================

player = Player()
portal = Portal()

fragments = []
enemies = []


# ============================================================
# SAFE RANDOM POSITION
# ============================================================

def random_position(min_distance=150):

    for _ in range(100):

        x = random.randint(250, WIDTH - 180)
        y = random.randint(140, HEIGHT - 80)

        distance = math.hypot(
            x - player.x,
            y - player.y
        )

        if distance > min_distance:
            return x, y

    return 500, 300


# ============================================================
# CREATE LEVEL
# ============================================================

def create_level():

    global fragments
    global enemies
    global fragments_collected
    global level_complete
    global player_invincible

    fragments = []
    enemies = []

    fragments_collected = 0
    level_complete = False

    player.reset()

    player_invincible = 0

    # Create fragments

    for _ in range(required_fragments):

        x, y = random_position(180)

        fragments.append(
            Fragment(x, y)
        )

    # Enemy count increases with level

    enemy_count = 2 + level

    for _ in range(enemy_count):

        x, y = random_position(300)

        enemies.append(
            Enemy(x, y)
        )


# ============================================================
# MESSAGE
# ============================================================

def show_message(text, duration=120):

    global message_text
    global message_timer

    message_text = text
    message_timer = duration


# ============================================================
# COLLECT FRAGMENTS
# ============================================================

def collect_fragments():

    global fragments_collected
    global score

    for fragment in fragments:

        if fragment.collected:
            continue

        try:
            fx = float(fragment.x)
            fy = float(fragment.y)
        except (TypeError, ValueError):
            continue

        distance = math.hypot(
            player.x - fx,
            player.y - fy
        )

        if distance <= 45:

            fragment.collected = True

            fragments_collected += 1

            score += 100

            show_message(
                "DATA FRAGMENT COLLECTED +100",
                70
            )


# ============================================================
# SHOOT LASER
# ============================================================

def shoot_laser(target):

    global score
    global laser_timer

    laser_timer = 8

    tx, ty = target

    # --------------------------------------------------------
    # COHEN-SUTHERLAND CLIPPING
    # --------------------------------------------------------

    clip_rect = (
        40,
        100,
        WIDTH - 40,
        HEIGHT - 35
    )

    clipped = cohen_sutherland_clip(
        player.x,
        player.y,
        tx,
        ty,
        clip_rect
    )

    # --------------------------------------------------------
    # LIANG-BARSKY CLIPPING
    # --------------------------------------------------------

    clipped_liang = liang_barsky_clip(
        player.x,
        player.y,
        tx,
        ty,
        clip_rect
    )

    # Check enemy hits

    for enemy in enemies:

        if clipped is None:
            continue

        x1, y1, x2, y2 = clipped

        closest_x = enemy.x
        closest_y = enemy.y

        dx = x2 - x1
        dy = y2 - y1

        if dx == 0 and dy == 0:
            continue

        t = (
            (closest_x - x1) * dx +
            (closest_y - y1) * dy
        ) / (dx * dx + dy * dy)

        t = max(0, min(1, t))

        px = x1 + t * dx
        py = y1 + t * dy

        distance = math.hypot(
            closest_x - px,
            closest_y - py
        )

        if distance < 28:

            enemy.hit_timer = 15

            # Move enemy away instead of removing immediately
            enemy.x = random.randint(
                WIDTH // 2,
                WIDTH - 150
            )

            enemy.y = random.randint(
                140,
                HEIGHT - 100
            )

            score += 50

            show_message(
                "GLITCH ENEMY HIT +50",
                45
            )

            break


# ============================================================
# DRAW LASER
# ============================================================

def draw_laser(surface, target):

    if laser_timer <= 0:
        return

    # DDA algorithm

    points = dda_line(
        player.x,
        player.y,
        target[0],
        target[1]
    )

    for x, y in points:

        if 0 <= x < WIDTH and 0 <= y < HEIGHT:

            pygame.draw.circle(
                surface,
                CYAN,
                (x, y),
                2
            )


# ============================================================
# BACKGROUND
# ============================================================

def draw_background(surface):

    surface.fill(BLACK)

    # Grid

    for x in range(0, WIDTH, 50):

        pygame.draw.line(
            surface,
            (20, 20, 38),
            (x, 90),
            (x, HEIGHT),
            1
        )

    for y in range(100, HEIGHT, 50):

        pygame.draw.line(
            surface,
            (20, 20, 38),
            (0, y),
            (WIDTH, y),
            1
        )

    # Random glitch lines

    random.seed(10)

    for _ in range(20):

        x = random.randint(0, WIDTH)
        y = random.randint(100, HEIGHT)

        length = random.randint(10, 70)

        pygame.draw.line(
            surface,
            DARK_GREY,
            (x, y),
            (x + length, y),
            1
        )


# ============================================================
# HEADER
# ============================================================

def draw_header(surface):

    pygame.draw.rect(
        surface,
        DARK,
        (0, 0, WIDTH, 90)
    )

    pygame.draw.line(
        surface,
        PURPLE,
        (0, 89),
        (WIDTH, 89),
        2
    )

    title = FONT_BIG.render(
        "GLITCH ESCAPE",
        True,
        CYAN
    )

    surface.blit(
        title,
        (25, 18)
    )

    subtitle = FONT_SMALL.render(
        "CG ALGORITHM SURVIVAL SYSTEM",
        True,
        LIGHT_PURPLE
    )

    surface.blit(
        subtitle,
        (28, 58)
    )


# ============================================================
# HUD
# ============================================================

def draw_hud(surface):

    # Level

    level_text = FONT.render(
        f"LEVEL: {level}",
        True,
        WHITE
    )

    surface.blit(
        level_text,
        (550, 20)
    )

    # Score

    score_text = FONT.render(
        f"SCORE: {score}",
        True,
        YELLOW
    )

    surface.blit(
        score_text,
        (550, 48)
    )

    # Data

    data_text = FONT.render(
        f"DATA: {fragments_collected}/{required_fragments}",
        True,
        LIGHT_PURPLE
    )

    surface.blit(
        data_text,
        (730, 20)
    )

    # Lives

    lives_text = FONT.render(
        f"LIVES: {lives}/3",
        True,
        RED
    )

    surface.blit(
        lives_text,
        (730, 48)
    )

    # Controls

    controls = FONT_SMALL.render(
        "WASD / ARROWS = MOVE     LEFT CLICK = LASER",
        True,
        GREY
    )

    surface.blit(
        controls,
        (20, HEIGHT - 28)
    )


# ============================================================
# CORRUPTION BAR
# ============================================================

def draw_corruption_bar(surface):

    bar_x = 900
    bar_y = 115

    bar_width = 150
    bar_height = 15

    # Border

    pygame.draw.rect(
        surface,
        GREY,
        (
            bar_x,
            bar_y,
            bar_width,
            bar_height
        ),
        2
    )

    # Corruption value based on enemies

    corruption = min(
        1,
        len(enemies) / 8
    )

    fill_width = int(
        bar_width * corruption
    )

    if fill_width > 0:

        pygame.draw.rect(
            surface,
            RED,
            (
                bar_x,
                bar_y,
                fill_width,
                bar_height
            )
        )

    text = FONT_SMALL.render(
        "CORRUPTION",
        True,
        RED
    )

    surface.blit(
        text,
        (bar_x, bar_y - 22)
    )


# ============================================================
# ALGORITHM DEMO PANEL
# ============================================================

def draw_algorithm_panel(surface):

    panel_x = 20
    panel_y = 110

    panel_width = 245
    panel_height = 175

    pygame.draw.rect(
        surface,
        (12, 12, 28),
        (
            panel_x,
            panel_y,
            panel_width,
            panel_height
        )
    )

    pygame.draw.rect(
        surface,
        PURPLE,
        (
            panel_x,
            panel_y,
            panel_width,
            panel_height
        ),
        2
    )

    title = FONT.render(
        "CG ALGORITHMS",
        True,
        CYAN
    )

    surface.blit(
        title,
        (panel_x + 15, panel_y + 12)
    )

    algorithms = [
        "01  DDA LINE",
        "02  BRESENHAM",
        "03  SCAN-LINE FILL",
        "04  FLOOD FILL",
        "05  SUTHERLAND-HODGMAN",
        "06  COHEN-SUTHERLAND",
        "07  LIANG-BARSKY"
    ]

    for i, text in enumerate(algorithms):

        rendered = FONT_SMALL.render(
            text,
            True,
            WHITE
        )

        surface.blit(
            rendered,
            (
                panel_x + 15,
                panel_y + 45 + i * 18
            )
        )


# ============================================================
# PORTAL INSTRUCTION
# ============================================================

def draw_portal_instruction(surface):

    if fragments_collected < required_fragments:

        text = FONT_SMALL.render(
            "COLLECT ALL DATA FRAGMENTS",
            True,
            GREY
        )

    else:

        text = FONT.render(
            "PORTAL UNLOCKED!",
            True,
            GREEN
        )

    surface.blit(
        text,
        (WIDTH - 270, HEIGHT - 60)
    )


# ============================================================
# UPDATE GAME
# ============================================================

def update_game():

    global game_over
    global level_complete
    global player_invincible
    global laser_timer
    global message_timer

    if game_over:
        return

    if level_complete:
        return

    # Player movement
    player.update()

    # Portal animation
    portal.update()

    # Fragment animation
    for fragment in fragments:
        fragment.update()

    # Enemy movement
    for enemy in enemies:
        enemy.update()

    # Collect data fragments
    collect_fragments()

    # Player invincibility countdown
    if player_invincible > 0:
        player_invincible -= 1

    # Laser timer
    if laser_timer > 0:
        laser_timer -= 1

    # Message timer
    if message_timer > 0:
        message_timer -= 1

    # --------------------------------------------------------
    # PORTAL COLLISION
    # --------------------------------------------------------

    if fragments_collected >= required_fragments:

        distance = math.hypot(
            player.x - portal.x,
            player.y - portal.y
        )

        if distance < 55:

            level_complete = True

            show_message(
                "LEVEL COMPLETE!",
                180
            )
        

# ============================================================
# DRAW GAME
# ============================================================

def draw_game(surface):

    draw_background(surface)

    draw_header(surface)

    draw_algorithm_panel(surface)

    draw_corruption_bar(surface)

    portal.draw(surface)

    for fragment in fragments:
        fragment.draw(surface)

    for enemy in enemies:
        enemy.draw(surface)

    player.draw(surface)

    draw_hud(surface)

    draw_portal_instruction(surface)

    # Message

    if message_timer > 0:

        message = FONT.render(
            message_text,
            True,
            CYAN
        )

        rect = message.get_rect(
            center=(WIDTH // 2, 100)
        )

        surface.blit(
            message,
            rect
        )


# ============================================================
# LEVEL COMPLETE SCREEN
# ============================================================

def draw_level_complete(surface):

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill(
        (5, 5, 20, 220)
    )

    surface.blit(
        overlay,
        (0, 0)
    )

    title = FONT_TITLE.render(
        "LEVEL COMPLETE!",
        True,
        GREEN
    )

    surface.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, 240)
        )
    )

    score_text = FONT_BIG.render(
        f"SCORE: {score}",
        True,
        YELLOW
    )

    surface.blit(
        score_text,
        score_text.get_rect(
            center=(WIDTH // 2, 320)
        )
    )

    next_text = FONT.render(
        "PRESS ENTER FOR NEXT LEVEL",
        True,
        WHITE
    )

    surface.blit(
        next_text,
        next_text.get_rect(
            center=(WIDTH // 2, 400)
        )
    )


# ============================================================
# GAME OVER SCREEN
# ============================================================

def draw_game_over(surface):

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill(
        (20, 0, 10, 225)
    )

    surface.blit(
        overlay,
        (0, 0)
    )

    title = FONT_TITLE.render(
        "SYSTEM CORRUPTED",
        True,
        RED
    )

    surface.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, 250)
        )
    )

    score_text = FONT_BIG.render(
        f"FINAL SCORE: {score}",
        True,
        YELLOW
    )

    surface.blit(
        score_text,
        score_text.get_rect(
            center=(WIDTH // 2, 330)
        )
    )

    restart = FONT.render(
        "PRESS R TO RESTART",
        True,
        WHITE
    )

    surface.blit(
        restart,
        restart.get_rect(
            center=(WIDTH // 2, 410)
        )
    )


# ============================================================
# MAIN GAME
# ============================================================

def main():

    global level
    global score
    global lives
    global game_over
    global level_complete
    global required_fragments

    running = True

    create_level()

    while running:

        clock.tick(60)

        # ----------------------------------------------------
        # EVENTS
        # ----------------------------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                running = False

            # Mouse shooting

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if not game_over and not level_complete:

                        shoot_laser(
                            event.pos
                        )

            # Keyboard

            elif event.type == pygame.KEYDOWN:

                # Restart

                if event.key == pygame.K_r:

                    if game_over:

                        level = 1
                        score = 0
                        lives = 3

                        game_over = False
                        level_complete = False

                        required_fragments = 3

                        create_level()

                # Next level

                if event.key == pygame.K_RETURN:

                    if level_complete:

                        level += 1

                        score += 250

                        lives = min(
                            3,
                            lives + 1
                        )

                        required_fragments = min(
                            5,
                            3 + level // 2
                        )

                        level_complete = False

                        create_level()

        # ----------------------------------------------------
        # UPDATE
        # ----------------------------------------------------

        update_game()

        # ----------------------------------------------------
        # DRAW
        # ----------------------------------------------------

        draw_game(screen)

        if level_complete:

            draw_level_complete(screen)

        if game_over:

            draw_game_over(screen)

        # Laser

        if pygame.mouse.get_pressed()[0]:

            if not game_over and not level_complete:

                draw_laser(
                    screen,
                    pygame.mouse.get_pos()
                )

        pygame.display.flip()

    pygame.quit()


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    main()