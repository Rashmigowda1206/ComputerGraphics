import pygame
import math
import random
import sys

pygame.init()

# ============================================================
# WINDOW
# ============================================================

WIDTH = 1536
HEIGHT = 1024

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PIZZA SLICE MASTER 3D")

CLOCK = pygame.time.Clock()
FPS = 60

# ============================================================
# COLORS
# ============================================================

BLACK = (8, 6, 5)
WHITE = (245, 242, 230)
GOLD = (255, 190, 20)
RED = (225, 35, 35)
GREEN = (55, 190, 65)

WOOD = (78, 40, 18)
WOOD_LIGHT = (105, 55, 25)

CRUST_DARK = (145, 67, 20)
CRUST = (190, 91, 27)
CRUST_LIGHT = (224, 132, 48)

CHEESE = (255, 196, 65)
CHEESE_LIGHT = (255, 218, 105)
TOMATO = (190, 45, 25)

ONION = (220, 125, 170)
CORN = (255, 204, 40)
CAPSICUM = (50, 165, 45)
MUSHROOM = (205, 170, 125)
CHILLI = (185, 30, 20)
OLIVE = (18, 18, 14)

# ============================================================
# FONTS
# ============================================================

FONT_TITLE = pygame.font.SysFont("arial", 58, bold=True)
FONT_BIG = pygame.font.SysFont("arial", 48, bold=True)
FONT_MED = pygame.font.SysFont("arial", 28, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 21, bold=True)
FONT_TINY = pygame.font.SysFont("arial", 16, bold=True)

# ============================================================
# GAME SETTINGS
# ============================================================

LEVEL_TARGETS = [5, 6, 8, 10]

LEVEL = 1
TARGET_SLICES = LEVEL_TARGETS[LEVEL - 1]

MAX_LIVES = 3
lives = MAX_LIVES

score = 0

game_state = "PLAYING"

# ============================================================
# PIZZA SETTINGS
# ============================================================

PIZZA_CENTER = (760, 555)

PIZZA_RADIUS = 345

# ============================================================
# CUT SETTINGS
# ============================================================

CUT_TOLERANCE = 0.22

# Gap between physically separated slices
SEPARATION_GAP = 22

# How far slices move away from center
SEPARATION_DISTANCE = 20

# Animation speed
SEPARATION_SPEED = 0.16

# ============================================================
# MOUSE
# ============================================================

dragging = False
drag_start = None
mouse_pos = (0, 0)

# ============================================================
# CUT DATA
# ============================================================

successful_cuts = []

# ============================================================
# ANIMATION
# ============================================================

separation_progress = 0.0

# ============================================================
# TOPPINGS
# ============================================================

random.seed(12345)

TOPPINGS = []

for _ in range(90):

    angle = random.uniform(0, math.tau)
    radius = random.uniform(45, PIZZA_RADIUS - 85)

    x = PIZZA_CENTER[0] + math.cos(angle) * radius
    y = PIZZA_CENTER[1] + math.sin(angle) * radius

    topping = random.choice([
        "onion",
        "corn",
        "cheese",
        "capsicum",
        "mushroom",
        "chilli",
        "olive"
    ])

    TOPPINGS.append({
        "x": x,
        "y": y,
        "type": topping
    })


# ============================================================
# REQUIRED COMPUTER GRAPHICS ALGORITHMS
# ============================================================

# ------------------------------------------------------------
# DDA LINE ALGORITHM
# ------------------------------------------------------------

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

        points.append(
            (round(x), round(y))
        )

        x += x_inc
        y += y_inc

    return points


# ------------------------------------------------------------
# BRESENHAM
# ------------------------------------------------------------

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


# ------------------------------------------------------------
# SCAN LINE FILLING
# ------------------------------------------------------------

def scanline_fill(surface, polygon, color):

    if len(polygon) < 3:
        return

    min_y = max(
        0,
        int(min(p[1] for p in polygon))
    )

    max_y = min(
        surface.get_height() - 1,
        int(max(p[1] for p in polygon))
    )

    for y in range(min_y, max_y + 1):

        intersections = []

        for i in range(len(polygon)):

            x1, y1 = polygon[i]
            x2, y2 = polygon[(i + 1) % len(polygon)]

            if y1 == y2:
                continue

            if min(y1, y2) <= y < max(y1, y2):

                x = (
                    x1 +
                    (y - y1) *
                    (x2 - x1) /
                    (y2 - y1)
                )

                intersections.append(x)

        intersections.sort()

        for i in range(
            0,
            len(intersections) - 1,
            2
        ):

            pygame.draw.line(
                surface,
                color,
                (
                    int(intersections[i]),
                    y
                ),
                (
                    int(intersections[i + 1]),
                    y
                )
            )


# ------------------------------------------------------------
# FLOOD FILL
# ------------------------------------------------------------

def flood_fill(surface, x, y, fill_color):

    if not (
        0 <= x < surface.get_width()
        and
        0 <= y < surface.get_height()
    ):
        return

    target = surface.get_at(
        (x, y)
    )[:3]

    if target == fill_color:
        return

    stack = [(x, y)]

    while stack:

        px, py = stack.pop()

        if not (
            0 <= px < surface.get_width()
            and
            0 <= py < surface.get_height()
        ):
            continue

        current = surface.get_at(
            (px, py)
        )[:3]

        if current != target:
            continue

        surface.set_at(
            (px, py),
            fill_color
        )

        stack.append((px + 1, py))
        stack.append((px - 1, py))
        stack.append((px, py + 1))
        stack.append((px, py - 1))


# ------------------------------------------------------------
# SUTHERLAND HODGMAN
# ------------------------------------------------------------

def sutherland_hodgman(polygon, rect):

    left, top, right, bottom = rect

    def inside(point, edge):

        x, y = point

        if edge == "left":
            return x >= left

        if edge == "right":
            return x <= right

        if edge == "top":
            return y >= top

        return y <= bottom

    def intersect(p1, p2, edge):

        x1, y1 = p1
        x2, y2 = p2

        if edge in ("left", "right"):

            x_edge = (
                left
                if edge == "left"
                else right
            )

            if x2 == x1:
                return p1

            t = (
                x_edge - x1
            ) / (x2 - x1)

            return (
                x_edge,
                y1 + t * (y2 - y1)
            )

        else:

            y_edge = (
                top
                if edge == "top"
                else bottom
            )

            if y2 == y1:
                return p1

            t = (
                y_edge - y1
            ) / (y2 - y1)

            return (
                x1 + t * (x2 - x1),
                y_edge
            )

    result = polygon[:]

    for edge in [
        "left",
        "right",
        "top",
        "bottom"
    ]:

        if not result:
            break

        input_list = result
        result = []

        previous = input_list[-1]

        for current in input_list:

            current_inside = inside(
                current,
                edge
            )

            previous_inside = inside(
                previous,
                edge
            )

            if current_inside:

                if not previous_inside:

                    result.append(
                        intersect(
                            previous,
                            current,
                            edge
                        )
                    )

                result.append(current)

            elif previous_inside:

                result.append(
                    intersect(
                        previous,
                        current,
                        edge
                    )
                )

            previous = current

    return result


# ------------------------------------------------------------
# COHEN SUTHERLAND
# ------------------------------------------------------------

INSIDE = 0
LEFT = 1
RIGHT = 2
BOTTOM = 4
TOP = 8


def compute_code(x, y, rect):

    left, top, right, bottom = rect

    code = INSIDE

    if x < left:
        code |= LEFT

    elif x > right:
        code |= RIGHT

    if y < top:
        code |= TOP

    elif y > bottom:
        code |= BOTTOM

    return code


def cohen_sutherland(
    x1,
    y1,
    x2,
    y2,
    rect
):

    left, top, right, bottom = rect

    code1 = compute_code(
        x1,
        y1,
        rect
    )

    code2 = compute_code(
        x2,
        y2,
        rect
    )

    while True:

        if not (code1 | code2):

            return (
                x1,
                y1,
                x2,
                y2
            )

        if code1 & code2:
            return None

        code_out = (
            code1
            if code1
            else code2
        )

        if code_out & TOP:

            if y2 == y1:
                return None

            x = (
                x1 +
                (x2 - x1) *
                (top - y1) /
                (y2 - y1)
            )

            y = top

        elif code_out & BOTTOM:

            if y2 == y1:
                return None

            x = (
                x1 +
                (x2 - x1) *
                (bottom - y1) /
                (y2 - y1)
            )

            y = bottom

        elif code_out & RIGHT:

            if x2 == x1:
                return None

            y = (
                y1 +
                (y2 - y1) *
                (right - x1) /
                (x2 - x1)
            )

            x = right

        else:

            if x2 == x1:
                return None

            y = (
                y1 +
                (y2 - y1) *
                (left - x1) /
                (x2 - x1)
            )

            x = left

        if code_out == code1:

            x1 = x
            y1 = y

            code1 = compute_code(
                x1,
                y1,
                rect
            )

        else:

            x2 = x
            y2 = y

            code2 = compute_code(
                x2,
                y2,
                rect
            )


# ------------------------------------------------------------
# LIANG BARSKY
# ------------------------------------------------------------

def liang_barsky(
    x1,
    y1,
    x2,
    y2,
    rect
):

    left, top, right, bottom = rect

    dx = x2 - x1
    dy = y2 - y1

    p = [
        -dx,
        dx,
        -dy,
        dy
    ]

    q = [
        x1 - left,
        right - x1,
        y1 - top,
        bottom - y1
    ]

    u1 = 0
    u2 = 1

    for pi, qi in zip(p, q):

        if pi == 0:

            if qi < 0:
                return None

        else:

            t = qi / pi

            if pi < 0:
                u1 = max(u1, t)

            else:
                u2 = min(u2, t)

    if u1 > u2:
        return None

    return (
        x1 + u1 * dx,
        y1 + u1 * dy,
        x1 + u2 * dx,
        y1 + u2 * dy
    )


# ============================================================
# BASIC DRAWING
# ============================================================

def text(
    message,
    font,
    color,
    x,
    y,
    center=False
):

    image = font.render(
        message,
        True,
        color
    )

    if center:

        x -= image.get_width() // 2
        y -= image.get_height() // 2

    SCREEN.blit(
        image,
        (int(x), int(y))
    )


def panel(rect):

    pygame.draw.rect(
        SCREEN,
        (22, 13, 8),
        rect,
        border_radius=16
    )

    pygame.draw.rect(
        SCREEN,
        GOLD,
        rect,
        2,
        border_radius=16
    )


# ============================================================
# RESTAURANT
# ============================================================

def draw_restaurant():

    SCREEN.fill(
        (45, 24, 13)
    )

    # Background wall
    pygame.draw.rect(
        SCREEN,
        (28, 17, 11),
        (0, 0, WIDTH, 260)
    )

    # Wooden table
    pygame.draw.rect(
        SCREEN,
        WOOD,
        (0, 245, WIDTH, HEIGHT - 245)
    )

    # Wood texture
    random.seed(500)

    for _ in range(180):

        x = random.randint(
            0,
            WIDTH
        )

        y = random.randint(
            270,
            HEIGHT
        )

        length = random.randint(
            30,
            150
        )

        pygame.draw.line(
            SCREEN,
            WOOD_LIGHT,
            (x, y),
            (
                x + length,
                y + random.randint(-3, 3)
            ),
            2
        )

    # Lights
    for x in [
        180,
        500,
        1000,
        1370
    ]:

        pygame.draw.line(
            SCREEN,
            BLACK,
            (x, 0),
            (x, 75),
            5
        )

        pygame.draw.circle(
            SCREEN,
            (180, 105, 25),
            (x, 105),
            35
        )

        pygame.draw.circle(
            SCREEN,
            (255, 185, 65),
            (x, 105),
            22
        )

    # Background tables
    for x in [
        90,
        410,
        1100,
        1470
    ]:

        pygame.draw.ellipse(
            SCREEN,
            (65, 33, 16),
            (
                x - 70,
                175,
                140,
                40
            )
        )

        pygame.draw.line(
            SCREEN,
            (35, 18, 9),
            (x, 210),
            (x, 255),
            7
        )

    # Neon sign
    pygame.draw.rect(
        SCREEN,
        (12, 10, 8),
        (65, 105, 245, 150),
        border_radius=12
    )

    text(
        "🍕",
        FONT_BIG,
        GOLD,
        187,
        140,
        True
    )

    text(
        "PIZZA",
        FONT_BIG,
        (255, 70, 40),
        187,
        185,
        True
    )

    text(
        "HOT & FRESH",
        FONT_SMALL,
        GREEN,
        187,
        225,
        True
    )


# ============================================================
# COKE
# ============================================================

def draw_coke():

    x = 130
    y = 675

    pygame.draw.ellipse(
        SCREEN,
        (30, 15, 8),
        (x - 65, y + 90, 130, 25)
    )

    # Glass
    pygame.draw.polygon(
        SCREEN,
        (115, 58, 25),
        [
            (x - 50, y),
            (x + 50, y),
            (x + 38, y + 105),
            (x - 38, y + 105)
        ]
    )

    # Cola
    pygame.draw.polygon(
        SCREEN,
        (55, 20, 8),
        [
            (x - 43, y + 10),
            (x + 43, y + 10),
            (x + 33, y + 92),
            (x - 33, y + 92)
        ]
    )

    # Ice
    for dx, dy in [
        (-20, 20),
        (5, 30),
        (20, 55),
        (-5, 65)
    ]:

        pygame.draw.polygon(
            SCREEN,
            (150, 130, 110),
            [
                (x + dx, y + dy),
                (x + dx + 16, y + dy - 5),
                (x + dx + 20, y + dy + 13),
                (x + dx + 3, y + dy + 18)
            ]
        )

    # Label
    pygame.draw.rect(
        SCREEN,
        (165, 30, 25),
        (x - 44, y + 45, 88, 30),
        border_radius=5
    )

    text(
        "COKE",
        FONT_TINY,
        WHITE,
        x,
        y + 60,
        True
    )

    # Straw
    pygame.draw.line(
        SCREEN,
        WHITE,
        (x + 10, y + 12),
        (x + 34, y - 75),
        7
    )


# ============================================================
# PIZZA TEXTURE SURFACE
# ============================================================

def create_pizza_surface():

    size = PIZZA_RADIUS * 2 + 20

    surf = pygame.Surface(
        (size, size),
        pygame.SRCALPHA
    )

    center = (
        size // 2,
        size // 2
    )

    radius = PIZZA_RADIUS

    # Outer crust
    pygame.draw.circle(
        surf,
        CRUST_DARK,
        center,
        radius
    )

    pygame.draw.circle(
        surf,
        CRUST,
        center,
        radius - 12
    )

    pygame.draw.circle(
        surf,
        CRUST_LIGHT,
        center,
        radius - 30
    )

    # Cheese
    pygame.draw.circle(
        surf,
        CHEESE,
        center,
        radius - 63
    )

    # Cheese texture
    random.seed(700)

    for _ in range(180):

        angle = random.uniform(
            0,
            math.tau
        )

        r = random.uniform(
            15,
            radius - 78
        )

        x = (
            center[0]
            + math.cos(angle) * r
        )

        y = (
            center[1]
            + math.sin(angle) * r
        )

        w = random.randint(5, 18)
        h = random.randint(3, 10)

        pygame.draw.ellipse(
            surf,
            random.choice([
                CHEESE_LIGHT,
                (240, 174, 45),
                (255, 225, 125)
            ]),
            (
                int(x),
                int(y),
                w,
                h
            )
        )

    # Baked spots
    random.seed(900)

    for _ in range(80):

        angle = random.uniform(
            0,
            math.tau
        )

        r = random.uniform(
            50,
            radius - 75
        )

        x = (
            center[0]
            + math.cos(angle) * r
        )

        y = (
            center[1]
            + math.sin(angle) * r
        )

        pygame.draw.circle(
            surf,
            (180, 90, 30),
            (int(x), int(y)),
            random.randint(2, 6)
        )

    # Toppings
    for item in TOPPINGS:

        x = (
            item["x"]
            - PIZZA_CENTER[0]
            + size // 2
        )

        y = (
            item["y"]
            - PIZZA_CENTER[1]
            + size // 2
        )

        draw_topping(
            surf,
            int(x),
            int(y),
            item["type"]
        )

    return surf


def draw_topping(
    surface,
    x,
    y,
    topping
):

    if topping == "onion":

        pygame.draw.arc(
            surface,
            ONION,
            (x - 14, y - 13, 28, 26),
            0,
            math.pi,
            4
        )

        pygame.draw.arc(
            surface,
            ONION,
            (x - 9, y - 9, 18, 18),
            0,
            math.pi,
            3
        )

    elif topping == "corn":

        pygame.draw.circle(
            surface,
            CORN,
            (x, y),
            7
        )

        pygame.draw.circle(
            surface,
            (255, 235, 100),
            (x - 2, y - 2),
            2
        )

    elif topping == "cheese":

        pygame.draw.polygon(
            surface,
            CHEESE_LIGHT,
            [
                (x - 11, y - 9),
                (x + 10, y - 7),
                (x + 7, y + 9),
                (x - 10, y + 7)
            ]
        )

    elif topping == "capsicum":

        pygame.draw.arc(
            surface,
            CAPSICUM,
            (x - 17, y - 11, 34, 22),
            0.15,
            2.95,
            8
        )

    elif topping == "mushroom":

        pygame.draw.ellipse(
            surface,
            MUSHROOM,
            (x - 15, y - 9, 30, 20)
        )

        pygame.draw.rect(
            surface,
            MUSHROOM,
            (x - 7, y, 14, 16),
            border_radius=4
        )

        pygame.draw.line(
            surface,
            (125, 90, 60),
            (x, y + 3),
            (x, y + 13),
            2
        )

    elif topping == "chilli":

        pygame.draw.circle(
            surface,
            CHILLI,
            (x, y),
            4
        )

        pygame.draw.line(
            surface,
            CHILLI,
            (x - 6, y + 5),
            (x + 6, y - 5),
            3
        )

    elif topping == "olive":

        pygame.draw.circle(
            surface,
            OLIVE,
            (x, y),
            12
        )

        pygame.draw.circle(
            surface,
            (100, 70, 30),
            (x, y),
            5
        )


PIZZA_SURFACE = create_pizza_surface()


# ============================================================
# TARGET CUT ANGLES
# ============================================================

def get_target_angles():

    # N slices require N radial boundaries.
    #
    # We use radial cuts from center to edge.
    #
    # This makes the final pizza look like N real pieces.

    angles = []

    start = -math.pi / 2

    for i in range(TARGET_SLICES):

        angles.append(
            start +
            i * math.tau / TARGET_SLICES
        )

    return angles


TARGET_ANGLES = get_target_angles()


# ============================================================
# ANGLE HELPERS
# ============================================================

def normalize_angle(angle):

    while angle < 0:
        angle += math.tau

    while angle >= math.tau:
        angle -= math.tau

    return angle


def angle_distance(a, b):

    d = abs(
        normalize_angle(a)
        -
        normalize_angle(b)
    )

    return min(
        d,
        math.tau - d
    )


# ============================================================
# IMPORTANT NEW FUNCTION:
# DETERMINE WHICH CUTS HAVE BEEN MADE
# ============================================================

def is_cut_complete(angle):

    for cut in successful_cuts:

        if angle_distance(
            angle,
            cut
        ) < 0.12:

            return True

    return False


# ============================================================
# PIZZA SLICE POLYGON
# ============================================================

def create_wedge_polygon(
    start_angle,
    end_angle,
    radius,
    center,
    segments=30
):

    cx, cy = center

    points = [
        (
            cx,
            cy
        )
    ]

    for i in range(segments + 1):

        t = i / segments

        angle = (
            start_angle
            +
            (end_angle - start_angle) * t
        )

        points.append(
            (
                cx + math.cos(angle) * radius,
                cy + math.sin(angle) * radius
            )
        )

    return points


# ============================================================
# DRAW ONE PHYSICALLY SEPARATED SLICE
# ============================================================

def draw_slice_piece(
    start_angle,
    end_angle,
    piece_index,
    progress
):

    # --------------------------------------------------------
    # Determine whether boundaries have been cut.
    # --------------------------------------------------------

    start_cut = is_cut_complete(
        start_angle
    )

    end_cut = is_cut_complete(
        end_angle
    )

    # --------------------------------------------------------
    # A slice only moves when one of its boundaries
    # has been cut.
    # --------------------------------------------------------

    movement = 0

    if start_cut:
        movement += 0.5

    if end_cut:
        movement += 0.5

    movement *= (
        SEPARATION_DISTANCE
        * progress
    )

    # --------------------------------------------------------
    # Move slice away from pizza center.
    # --------------------------------------------------------

    mid_angle = (
        start_angle +
        end_angle
    ) / 2

    offset_x = (
        math.cos(mid_angle)
        * movement
    )

    offset_y = (
        math.sin(mid_angle)
        * movement
    )

    # --------------------------------------------------------
    # Gap at the boundaries.
    # --------------------------------------------------------

    gap = 0

    if start_cut:
        gap += (
            SEPARATION_GAP
            * progress
            * 0.5
        )

    if end_cut:
        gap += (
            SEPARATION_GAP
            * progress
            * 0.5
        )

    angle_gap = (
        gap / PIZZA_RADIUS
    )

    draw_start = (
        start_angle
        +
        angle_gap
    )

    draw_end = (
        end_angle
        -
        angle_gap
    )

    if draw_end <= draw_start:
        return

    # --------------------------------------------------------
    # Create mask for wedge.
    # --------------------------------------------------------

    size = PIZZA_RADIUS * 2 + 40

    mask = pygame.Surface(
        (size, size),
        pygame.SRCALPHA
    )

    local_center = (
        size // 2,
        size // 2
    )

    polygon = create_wedge_polygon(
        draw_start,
        draw_end,
        PIZZA_RADIUS + 5,
        local_center,
        40
    )

    # Shift polygon according to slice movement
    moved_polygon = []

    for x, y in polygon:

        moved_polygon.append(
            (
                x + offset_x,
                y + offset_y
            )
        )

    # --------------------------------------------------------
    # Sutherland-Hodgman is used here to clip the wedge.
    # --------------------------------------------------------

    clipped = sutherland_hodgman(
        moved_polygon,
        (
            0,
            0,
            size - 1,
            size - 1
        )
    )

    if len(clipped) < 3:
        return

    # --------------------------------------------------------
    # Draw clipped pizza texture into mask.
    # --------------------------------------------------------

    scanline_fill(
        mask,
        clipped,
        (255, 255, 255, 255)
    )

    # --------------------------------------------------------
    # Create RGBA copy of pizza texture.
    # --------------------------------------------------------

    texture = PIZZA_SURFACE.copy()

    # Resize if required
    texture_rect = texture.get_rect(
        center=local_center
    )

    # --------------------------------------------------------
    # Use mask to extract pizza wedge.
    # --------------------------------------------------------

    piece = pygame.Surface(
        (size, size),
        pygame.SRCALPHA
    )

    piece.blit(
        texture,
        texture_rect
    )

    piece.blit(
        mask,
        (0, 0),
        special_flags=pygame.BLEND_RGBA_MULT
    )

    # --------------------------------------------------------
    # Add thickness/shadow underneath.
    # --------------------------------------------------------

    shadow = pygame.Surface(
        (size, size),
        pygame.SRCALPHA
    )

    shadow_color = (
        40,
        18,
        5,
        160
    )

    shadow_polygon = [
        (
            int(x + 5),
            int(y + 10)
        )
        for x, y in clipped
    ]

    pygame.draw.polygon(
        shadow,
        shadow_color,
        shadow_polygon
    )

    SCREEN.blit(
        shadow,
        (
            PIZZA_CENTER[0]
            - size // 2,
            PIZZA_CENTER[1]
            - size // 2
        )
    )

    SCREEN.blit(
        piece,
        (
            PIZZA_CENTER[0]
            - size // 2,
            PIZZA_CENTER[1]
            - size // 2
        )
    )

    # --------------------------------------------------------
    # Draw crust edge highlight around piece.
    # --------------------------------------------------------

    edge_points = []

    for i in range(31):

        t = i / 30

        angle = (
            draw_start
            +
            (draw_end - draw_start)
            * t
        )

        x = (
            PIZZA_CENTER[0]
            +
            offset_x
            +
            math.cos(angle)
            * PIZZA_RADIUS
        )

        y = (
            PIZZA_CENTER[1]
            +
            offset_y
            +
            math.sin(angle)
            * PIZZA_RADIUS
        )

        edge_points.append(
            (int(x), int(y))
        )

    if len(edge_points) > 1:

        pygame.draw.line(
            SCREEN,
            (235, 145, 55),
            edge_points[0],
            edge_points[-1],
            4
        )


# ============================================================
# DRAW COMPLETE PIZZA AS SEPARATE PIECES
# ============================================================

def draw_separated_pizza():

    global separation_progress

    target_progress = (
        1.0
        if successful_cuts
        else 0.0
    )

    separation_progress += (
        target_progress
        -
        separation_progress
    ) * SEPARATION_SPEED

    # --------------------------------------------------------
    # Draw wooden board first.
    # --------------------------------------------------------

    cx, cy = PIZZA_CENTER

    pygame.draw.ellipse(
        SCREEN,
        (35, 17, 7),
        (
            cx - PIZZA_RADIUS - 38,
            cy - PIZZA_RADIUS + 30,
            (PIZZA_RADIUS + 38) * 2,
            (PIZZA_RADIUS + 38) * 2
        )
    )

    pygame.draw.ellipse(
        SCREEN,
        (75, 38, 15),
        (
            cx - PIZZA_RADIUS - 30,
            cy - PIZZA_RADIUS - 30,
            (PIZZA_RADIUS + 30) * 2,
            (PIZZA_RADIUS + 30) * 2
        )
    )

    # --------------------------------------------------------
    # Draw each wedge separately.
    # --------------------------------------------------------

    for i in range(TARGET_SLICES):

        start_angle = TARGET_ANGLES[i]

        end_angle = TARGET_ANGLES[
            (i + 1) % TARGET_SLICES
        ]

        # Wrap final angle
        if end_angle <= start_angle:

            end_angle += math.tau

        draw_slice_piece(
            start_angle,
            end_angle,
            i,
            separation_progress
        )

    # --------------------------------------------------------
    # Center shadow.
    # --------------------------------------------------------

    pygame.draw.circle(
        SCREEN,
        (120, 50, 10),
        PIZZA_CENTER,
        8
    )


# ============================================================
# DRAW CUT GUIDES
# ============================================================

def draw_cut_guides():

    cx, cy = PIZZA_CENTER

    for angle in TARGET_ANGLES:

        if is_cut_complete(angle):
            continue

        start_radius = 18
        end_radius = PIZZA_RADIUS - 8

        x1 = (
            cx +
            math.cos(angle)
            * start_radius
        )

        y1 = (
            cy +
            math.sin(angle)
            * start_radius
        )

        x2 = (
            cx +
            math.cos(angle)
            * end_radius
        )

        y2 = (
            cy +
            math.sin(angle)
            * end_radius
        )

        # DDA algorithm creates the guide
        points = dda_line(
            x1,
            y1,
            x2,
            y2
        )

        # Dashed line
        for i in range(
            0,
            len(points),
            18
        ):

            segment = points[
                i:i + 10
            ]

            if len(segment) >= 2:

                pygame.draw.line(
                    SCREEN,
                    WHITE,
                    segment[0],
                    segment[-1],
                    3
                )


# ============================================================
# DRAW SUCCESSFUL CUT LINES
# ============================================================

def draw_successful_cut_lines():

    cx, cy = PIZZA_CENTER

    for angle in successful_cuts:

        x1 = (
            cx +
            math.cos(angle)
            * 20
        )

        y1 = (
            cy +
            math.sin(angle)
            * 20
        )

        x2 = (
            cx +
            math.cos(angle)
            * PIZZA_RADIUS
        )

        y2 = (
            cy +
            math.sin(angle)
            * PIZZA_RADIUS
        )

        # Bresenham algorithm
        points = bresenham_line(
            x1,
            y1,
            x2,
            y2
        )

        # Dark cutting gap
        if len(points) > 1:

            pygame.draw.line(
                SCREEN,
                (45, 20, 5),
                points[0],
                points[-1],
                6
            )


# ============================================================
# HANDS
# ============================================================

def draw_hand(x, y):

    # Sleeve
    pygame.draw.ellipse(
        SCREEN,
        (20, 36, 55),
        (
            x - 85,
            y + 25,
            160,
            115
        )
    )

    # Palm
    pygame.draw.ellipse(
        SCREEN,
        (207, 135, 77),
        (
            x - 48,
            y - 15,
            95,
            105
        )
    )

    # Fingers
    for i in range(4):

        fx = x - 38 + i * 20

        pygame.draw.ellipse(
            SCREEN,
            (220, 147, 88),
            (
                fx,
                y - 70,
                21,
                65
            )
        )


# ============================================================
# KNIFE
# ============================================================

def draw_knife():

    if not dragging:
        return

    x, y = mouse_pos

    # Blade
    pygame.draw.polygon(
        SCREEN,
        (225, 225, 220),
        [
            (x, y),
            (x - 110, y + 28),
            (x - 20, y + 48)
        ]
    )

    # Blade shine
    pygame.draw.line(
        SCREEN,
        WHITE,
        (x - 5, y + 3),
        (x - 90, y + 28),
        3
    )

    # Handle
    pygame.draw.polygon(
        SCREEN,
        (45, 45, 45),
        [
            (x - 22, y + 37),
            (x - 105, y + 67),
            (x - 113, y + 48),
            (x - 32, y + 22)
        ]
    )

    # Handle shine
    pygame.draw.line(
        SCREEN,
        (150, 150, 150),
        (x - 35, y + 35),
        (x - 95, y + 56),
        3
    )


# ============================================================
# MENU BOARD
# ============================================================

def draw_menu():

    rect = (
        1260,
        180,
        235,
        280
    )

    panel(rect)

    text(
        "TODAY'S SPECIAL",
        FONT_SMALL,
        GOLD,
        1280,
        205
    )

    text(
        "PIZZA    $8.99",
        FONT_SMALL,
        WHITE,
        1280,
        260
    )

    text(
        "COKE     $1.99",
        FONT_SMALL,
        WHITE,
        1280,
        305
    )

    text(
        "FRESH & HOT!",
        FONT_SMALL,
        GOLD,
        1280,
        365
    )


# ============================================================
# ALGORITHM PANEL
# ============================================================

def draw_algorithm_panel():

    rect = (
        1180,
        525,
        335,
        315
    )

    panel(rect)

    text(
        "ALGORITHMS USED",
        FONT_SMALL,
        GOLD,
        1205,
        550
    )

    algorithms = [
        "✓ DDA LINE ALGORITHM",
        "✓ BRESENHAM'S ALGORITHM",
        "✓ SCAN LINE FILLING",
        "✓ FLOOD FILL",
        "✓ SUTHERLAND HODGMAN",
        "✓ COHEN SUTHERLAND",
        "✓ LIANG BARSKY"
    ]

    y = 595

    for item in algorithms:

        text(
            item,
            FONT_TINY,
            GREEN,
            1205,
            y
        )

        y += 33


# ============================================================
# INGREDIENT BAR
# ============================================================

def draw_ingredient_bar():

    rect = (
        265,
        900,
        1010,
        70
    )

    pygame.draw.rect(
        SCREEN,
        (25, 15, 8),
        rect,
        border_radius=15
    )

    ingredients = [
        ("ONION", ONION),
        ("CORN", CORN),
        ("CHEESE", CHEESE),
        ("CAPSICUM", CAPSICUM),
        ("MUSHROOM", MUSHROOM),
        ("CHILLI", CHILLI),
        ("OLIVES", OLIVE)
    ]

    x = 300

    for name, color in ingredients:

        pygame.draw.circle(
            SCREEN,
            color,
            (x, 935),
            13
        )

        text(
            name,
            FONT_TINY,
            WHITE,
            x + 20,
            927
        )

        x += 140


# ============================================================
# HUD
# ============================================================

def draw_hud():

    # Title
    text(
        "PIZZA SLICE MASTER 3D",
        FONT_TITLE,
        GOLD,
        28,
        25
    )

    text(
        f"LEVEL {LEVEL} | TARGET: {TARGET_SLICES} SLICES",
        FONT_MED,
        WHITE,
        30,
        95
    )

    # Objective
    panel(
        (
            570,
            35,
            420,
            90
        )
    )

    text(
        f"CUT THE PIZZA INTO {TARGET_SLICES} SLICES!",
        FONT_SMALL,
        WHITE,
        780,
        70,
        True
    )

    # Score
    panel(
        (
            1200,
            20,
            310,
            150
        )
    )

    text(
        f"SCORE: {score}",
        FONT_MED,
        GOLD,
        1220,
        35
    )

    text(
        f"Slices Cut: {len(successful_cuts)} / {TARGET_SLICES}",
        FONT_SMALL,
        WHITE,
        1220,
        80
    )

    text(
        "Lives:",
        FONT_SMALL,
        RED,
        1220,
        120
    )

    for i in range(3):

        color = (
            RED
            if i < lives
            else
            (65, 35, 30)
        )

        text(
            "♥",
            FONT_MED,
            color,
            1295 + i * 35,
            113
        )


# ============================================================
# CUT VALIDATION
# ============================================================

def validate_player_cut(
    start,
    end
):

    # Pizza clipping rectangle
    rect = (
        PIZZA_CENTER[0] - PIZZA_RADIUS,
        PIZZA_CENTER[1] - PIZZA_RADIUS,
        PIZZA_CENTER[0] + PIZZA_RADIUS,
        PIZZA_CENTER[1] + PIZZA_RADIUS
    )

    # Cohen-Sutherland
    clipped = cohen_sutherland(
        start[0],
        start[1],
        end[0],
        end[1],
        rect
    )

    # Liang-Barsky
    clipped2 = liang_barsky(
        start[0],
        start[1],
        end[0],
        end[1],
        rect
    )

    if clipped is None:
        return False, None

    if clipped2 is None:
        return False, None

    # --------------------------------------------------------
    # Require the player to begin and end near pizza.
    # --------------------------------------------------------

    start_distance = math.hypot(
        start[0] - PIZZA_CENTER[0],
        start[1] - PIZZA_CENTER[1]
    )

    end_distance = math.hypot(
        end[0] - PIZZA_CENTER[0],
        end[1] - PIZZA_CENTER[1]
    )

    if (
        start_distance > PIZZA_RADIUS + 100
        and
        end_distance > PIZZA_RADIUS + 100
    ):
        return False, None

    # --------------------------------------------------------
    # Find closest point on line to center.
    # --------------------------------------------------------

    x1, y1 = start
    x2, y2 = end

    dx = x2 - x1
    dy = y2 - y1

    length_squared = (
        dx * dx +
        dy * dy
    )

    if length_squared == 0:
        return False, None

    t = (
        (
            PIZZA_CENTER[0] - x1
        ) * dx
        +
        (
            PIZZA_CENTER[1] - y1
        ) * dy
    ) / length_squared

    t = max(
        0,
        min(1, t)
    )

    closest_x = (
        x1 +
        t * dx
    )

    closest_y = (
        y1 +
        t * dy
    )

    distance = math.hypot(
        closest_x - PIZZA_CENTER[0],
        closest_y - PIZZA_CENTER[1]
    )

    # --------------------------------------------------------
    # IMPORTANT:
    # The cut must pass close to the center.
    # --------------------------------------------------------

    if distance > 65:
        return False, None

    # --------------------------------------------------------
    # Calculate line orientation.
    # --------------------------------------------------------

    angle = math.atan2(
        dy,
        dx
    )

    angle = normalize_angle(angle)

    return True, angle


# ============================================================
# MATCH CUT TO TARGET
# ============================================================

def find_target_cut(angle):

    best_target = None
    best_distance = 999

    for target in TARGET_ANGLES:

        # A straight line has two directions,
        # so compare both directions.
        d1 = angle_distance(
            angle,
            target
        )

        d2 = angle_distance(
            angle,
            target + math.pi
        )

        d = min(d1, d2)

        if d < best_distance:

            best_distance = d
            best_target = target

    if best_distance <= CUT_TOLERANCE:

        return best_target

    return None


# ============================================================
# PROCESS CUT
# ============================================================

def process_cut(
    start,
    end
):

    global lives
    global score
    global game_state

    valid, angle = validate_player_cut(
        start,
        end
    )

    if not valid:

        lives -= 1

        if lives <= 0:
            game_state = "FAILED"

        return

    target = find_target_cut(
        angle
    )

    if target is None:

        lives -= 1

        if lives <= 0:
            game_state = "FAILED"

        return

    # Duplicate cut
    if is_cut_complete(target):

        lives -= 1

        if lives <= 0:
            game_state = "FAILED"

        return

    # --------------------------------------------------------
    # SUCCESSFUL CUT
    # --------------------------------------------------------

    successful_cuts.append(
        target
    )

    score += 100

    # Immediately trigger physical separation.
    # draw_separated_pizza() sees this cut on next frame.

    if len(successful_cuts) >= TARGET_SLICES:

        score += lives * 250

        game_state = "SUCCESS"


# ============================================================
# RESULT SCREEN
# ============================================================

def draw_result():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill(
        (0, 0, 0, 185)
    )

    SCREEN.blit(
        overlay,
        (0, 0)
    )

    if game_state == "SUCCESS":

        text(
            "LEVEL COMPLETE!",
            FONT_TITLE,
            GOLD,
            WIDTH // 2,
            380,
            True
        )

        text(
            "🍕 ALL SLICES SEPARATED!",
            FONT_BIG,
            GREEN,
            WIDTH // 2,
            450,
            True
        )

        text(
            f"FINAL SCORE: {score}",
            FONT_BIG,
            WHITE,
            WIDTH // 2,
            520,
            True
        )

        text(
            "PRESS ENTER FOR NEXT LEVEL",
            FONT_SMALL,
            WHITE,
            WIDTH // 2,
            600,
            True
        )

    elif game_state == "FAILED":

        text(
            "LEVEL FAILED!",
            FONT_TITLE,
            RED,
            WIDTH // 2,
            390,
            True
        )

        text(
            "TOO MANY INCORRECT CUTS",
            FONT_BIG,
            WHITE,
            WIDTH // 2,
            465,
            True
        )

        text(
            "PRESS R TO RETRY",
            FONT_SMALL,
            GOLD,
            WIDTH // 2,
            550,
            True
        )


# ============================================================
# RESET
# ============================================================

def reset_level():

    global successful_cuts
    global lives
    global game_state
    global TARGET_SLICES
    global TARGET_ANGLES
    global separation_progress

    TARGET_SLICES = LEVEL_TARGETS[
        LEVEL - 1
    ]

    TARGET_ANGLES = get_target_angles()

    successful_cuts = []

    lives = MAX_LIVES

    separation_progress = 0

    game_state = "PLAYING"


# ============================================================
# NEXT LEVEL
# ============================================================

def next_level():

    global LEVEL

    LEVEL += 1

    if LEVEL > len(LEVEL_TARGETS):

        LEVEL = 1

    reset_level()


# ============================================================
# MAIN DRAW
# ============================================================

def draw_game():

    draw_restaurant()

    # ========================================================
    # PIZZA
    # ========================================================

    draw_separated_pizza()

    # Guides disappear after successful cut
    if game_state == "PLAYING":

        draw_cut_guides()

    # Dark cutting gaps
    draw_successful_cut_lines()

    # ========================================================
    # RESTAURANT OBJECTS
    # ========================================================

    draw_coke()

    draw_menu()

    # ========================================================
    # HUD
    # ========================================================

    draw_hud()

    draw_algorithm_panel()

    draw_ingredient_bar()

    # ========================================================
    # HANDS
    # ========================================================

    draw_hand(
        145,
        800
    )

    draw_hand(
        1360,
        800
    )

    # ========================================================
    # KNIFE
    # ========================================================

    draw_knife()

    # ========================================================
    # INSTRUCTIONS
    # ========================================================

    panel(
        (
            485,
            820,
            570,
            65
        )
    )

    text(
        "🔪 DRAG KNIFE FROM EDGE THROUGH CENTER",
        FONT_SMALL,
        WHITE,
        770,
        852,
        True
    )

    # ========================================================
    # RESULT
    # ========================================================

    if game_state != "PLAYING":

        draw_result()


# ============================================================
# MAIN LOOP
# ============================================================

running = True

while running:

    CLOCK.tick(FPS)

    # --------------------------------------------------------
    # EVENTS
    # --------------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        # ----------------------------------------------------
        # Mouse down
        # ----------------------------------------------------

        elif event.type == pygame.MOUSEBUTTONDOWN:

            if (
                event.button == 1
                and
                game_state == "PLAYING"
            ):

                dragging = True

                drag_start = (
                    event.pos
                )

                mouse_pos = event.pos

        # ----------------------------------------------------
        # Mouse movement
        # ----------------------------------------------------

        elif event.type == pygame.MOUSEMOTION:

            mouse_pos = event.pos

        # ----------------------------------------------------
        # Mouse up
        # ----------------------------------------------------

        elif event.type == pygame.MOUSEBUTTONUP:

            if (
                event.button == 1
                and
                dragging
            ):

                drag_end = event.pos

                dragging = False

                process_cut(
                    drag_start,
                    drag_end
                )

        # ----------------------------------------------------
        # Keyboard
        # ----------------------------------------------------

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                running = False

            elif (
                event.key == pygame.K_r
                and
                game_state == "FAILED"
            ):

                reset_level()

            elif (
                event.key == pygame.K_RETURN
                and
                game_state == "SUCCESS"
            ):

                next_level()

    # --------------------------------------------------------
    # DRAW
    # --------------------------------------------------------

    draw_game()

    pygame.display.flip()


pygame.quit()
sys.exit()