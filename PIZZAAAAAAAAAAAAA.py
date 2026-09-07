import pygame
import math
import random

# ============================================================
# PIZZA SLICE MASTER 3D - PYGAME
# No external images required.
# Features:
# - 3D-style restaurant atmosphere
# - Physically separated pizza slices after every valid cut
# - Score is awarded ONLY after every required slice is separated
# - Onion, corn, cheese, capsicum, mushroom, chilli flakes, olives
# - Coke glass/can
# - Animated display hands
# - DDA, Bresenham, Scan-Line, Flood Fill, Sutherland-Hodgman,
#   Cohen-Sutherland and Liang-Barsky algorithms retained
# ============================================================

import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pizza Slice Master 3D - Restaurant Edition")
clock = pygame.time.Clock()
FPS = 60

# ----------------------------- FONTS --------------------------
TITLE = pygame.font.SysFont("arial", 40, True)
BIG = pygame.font.SysFont("arial", 32, True)
FONT = pygame.font.SysFont("arial", 24, True)
SMALL = pygame.font.SysFont("arial", 17)
TINY = pygame.font.SysFont("arial", 13)

# ----------------------------- COLORS --------------------------
WHITE = (255, 255, 255)
BLACK = (15, 10, 8)
DARK = (25, 16, 13)
WOOD = (82, 42, 24)
WOOD2 = (120, 65, 30)
WALL = (54, 34, 28)
GOLD = (255, 210, 70)
GOLD2 = (244, 166, 45)
CHEESE = (247, 190, 55)
CHEESE_LIGHT = (255, 225, 105)
CRUST = (185, 88, 24)
CRUST_DARK = (100, 42, 15)
SAUCE = (178, 45, 24)
PEPPERONI = (180, 34, 24)
PEPPERONI_DARK = (100, 20, 15)
ONION = (238, 220, 230)
CORN = (255, 215, 45)
CAPSICUM = (50, 150, 60)
MUSHROOM = (205, 185, 155)
OLIVE = (25, 25, 22)
CHILLI = (195, 40, 30)
RED = (225, 50, 40)
GREEN = (55, 205, 95)
BLUE = (65, 150, 235)
COCA = (235, 235, 235)
COKE_RED = (190, 25, 25)

# ----------------------------- PIZZA --------------------------
CX, CY = 560, 425
RADIUS = 225
CRUST_R = RADIUS + 14

# ----------------------------- GAME ---------------------------
level = 1
required_cuts = 4
valid_cuts = []
score = 0
lives = 3
game_state = "PLAYING"

dragging = False
knife_start = None
knife_pos = None

message = ""
message_color = WHITE
message_timer = 0

# A cut creates a boundary. The actual slices are reconstructed
# from ALL cut angles, so pieces physically separate immediately.
cut_angles = []

# Animation amount for separation.
separation_amount = 0.0
target_separation = 0.0
separation_speed = 5.0

# Score lock: score is NOT awarded per cut.
score_awarded_for_level = False

# Deterministic toppings so they stay in the same locations.
random.seed(2026)

TOPPINGS = []
for i in range(95):
    a = random.uniform(0, math.tau)
    r = random.uniform(22, RADIUS - 28)
    kind = random.choice([
        "pepperoni", "onion", "corn", "capsicum",
        "mushroom", "chilli", "olive", "cheese"
    ])
    TOPPINGS.append((a, r, kind))

# ---------------------- BASIC GRAPHICS ------------------------
def dda_line(x1, y1, x2, y2):
    points = []
    dx, dy = x2 - x1, y2 - y1
    steps = int(max(abs(dx), abs(dy)))
    if steps == 0:
        return [(round(x1), round(y1))]
    x_inc, y_inc = dx / steps, dy / steps
    x, y = x1, y1
    for _ in range(steps + 1):
        points.append((round(x), round(y)))
        x += x_inc
        y += y_inc
    return points


def bresenham_line(x1, y1, x2, y2):
    points = []
    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    error = dx - dy
    while True:
        points.append((x1, y1))
        if x1 == x2 and y1 == y2:
            break
        e2 = 2 * error
        if e2 > -dy:
            error -= dy
            x1 += sx
        if e2 < dx:
            error += dx
            y1 += sy
    return points


def scanline_fill(surface, polygon, color):
    if len(polygon) < 3:
        return
    min_y = max(0, min(p[1] for p in polygon))
    max_y = min(HEIGHT - 1, max(p[1] for p in polygon))
    for y in range(min_y, max_y + 1):
        intersections = []
        for i in range(len(polygon)):
            p1 = polygon[i]
            p2 = polygon[(i + 1) % len(polygon)]
            if p1[1] == p2[1]:
                continue
            if min(p1[1], p2[1]) <= y < max(p1[1], p2[1]):
                x = p1[0] + (y - p1[1]) * (p2[0] - p1[0]) / (p2[1] - p1[1])
                intersections.append(int(x))
        intersections.sort()
        for i in range(0, len(intersections) - 1, 2):
            pygame.draw.line(
                surface, color,
                (intersections[i], y),
                (intersections[i + 1], y)
            )


def flood_fill(surface, start, old_color, new_color):
    if old_color == new_color:
        return
    w, h = surface.get_size()
    stack = [start]
    while stack:
        x, y = stack.pop()
        if not (0 <= x < w and 0 <= y < h):
            continue
        if surface.get_at((x, y))[:3] != old_color:
            continue
        surface.set_at((x, y), new_color)
        stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])


# --------------------- CLIPPING ALGORITHMS --------------------
def sutherland_hodgman(polygon, xmin, ymin, xmax, ymax):
    def inside(p, edge):
        x, y = p
        return (
            x >= xmin if edge == "left" else
            x <= xmax if edge == "right" else
            y >= ymin if edge == "top" else
            y <= ymax
        )

    def intersection(p1, p2, edge):
        x1, y1 = p1
        x2, y2 = p2
        if edge in ("left", "right"):
            x = xmin if edge == "left" else xmax
            if x2 == x1:
                return int(x), int(y1)
            y = y1 + (y2 - y1) * (x - x1) / (x2 - x1)
            return int(x), int(y)
        y = ymin if edge == "top" else ymax
        if y2 == y1:
            return int(x1), int(y)
        x = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
        return int(x), int(y)

    output = polygon[:]
    for edge in ("left", "right", "top", "bottom"):
        if not output:
            break
        inp = output
        output = []
        prev = inp[-1]
        for cur in inp:
            ci = inside(cur, edge)
            pi = inside(prev, edge)
            if ci:
                if not pi:
                    output.append(intersection(prev, cur, edge))
                output.append(cur)
            elif pi:
                output.append(intersection(prev, cur, edge))
            prev = cur
    return output


INSIDE = 0
LEFT = 1
RIGHT = 2
TOP = 4
BOTTOM = 8


def region_code(x, y, xmin, ymin, xmax, ymax):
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


def cohen_sutherland(x1, y1, x2, y2, xmin, ymin, xmax, ymax):
    c1 = region_code(x1, y1, xmin, ymin, xmax, ymax)
    c2 = region_code(x2, y2, xmin, ymin, xmax, ymax)

    while True:
        if c1 == 0 and c2 == 0:
            return True
        if c1 & c2:
            return False

        code = c1 if c1 else c2

        if code & TOP:
            if y2 == y1:
                return False
            x = x1 + (x2 - x1) * (ymin - y1) / (y2 - y1)
            y = ymin
        elif code & BOTTOM:
            if y2 == y1:
                return False
            x = x1 + (x2 - x1) * (ymax - y1) / (y2 - y1)
            y = ymax
        elif code & RIGHT:
            if x2 == x1:
                return False
            y = y1 + (y2 - y1) * (xmax - x1) / (x2 - x1)
            x = xmax
        else:
            if x2 == x1:
                return False
            y = y1 + (y2 - y1) * (xmin - x1) / (x2 - x1)
            x = xmin

        if code == c1:
            x1, y1 = x, y
            c1 = region_code(x1, y1, xmin, ymin, xmax, ymax)
        else:
            x2, y2 = x, y
            c2 = region_code(x2, y2, xmin, ymin, xmax, ymax)


def liang_barsky(x1, y1, x2, y2, xmin, ymin, xmax, ymax):
    dx, dy = x2 - x1, y2 - y1
    p = [-dx, dx, -dy, dy]
    q = [x1 - xmin, xmax - x1, y1 - ymin, ymax - y1]
    u1, u2 = 0, 1

    for pi, qi in zip(p, q):
        if pi == 0:
            if qi < 0:
                return False
        else:
            r = qi / pi
            if pi < 0:
                if r > u2:
                    return False
                u1 = max(u1, r)
            else:
                if r < u1:
                    return False
                u2 = min(u2, r)
    return True


# ------------------------- GEOMETRY ----------------------------
def distance(p):
    return math.hypot(p[0] - CX, p[1] - CY)


def circle_intersections(start, end):
    x1, y1 = start
    x2, y2 = end
    dx, dy = x2 - x1, y2 - y1
    fx, fy = x1 - CX, y1 - CY
    a = dx * dx + dy * dy
    if a == 0:
        return []
    b = 2 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - RADIUS * RADIUS
    disc = b * b - 4 * a * c
    if disc <= 0:
        return []
    root = math.sqrt(disc)
    t1 = (-b - root) / (2 * a)
    t2 = (-b + root) / (2 * a)
    return sorted(t for t in (t1, t2) if 0 <= t <= 1)


def line_angle(start, end):
    return math.atan2(end[1] - start[1], end[0] - start[0]) % math.pi


def valid_cut(start, end):
    total = math.dist(start, end)
    if total < RADIUS * 1.5:
        return False

    if distance(start) <= RADIUS or distance(end) <= RADIUS:
        return False

    xmin, xmax = CX - RADIUS, CX + RADIUS
    ymin, ymax = CY - RADIUS, CY + RADIUS

    if not cohen_sutherland(
        start[0], start[1], end[0], end[1],
        xmin, ymin, xmax, ymax
    ):
        return False

    if not liang_barsky(
        start[0], start[1], end[0], end[1],
        xmin, ymin, xmax, ymax
    ):
        return False

    hits = circle_intersections(start, end)
    if len(hits) != 2:
        return False

    inside_len = total * (hits[1] - hits[0])
    if inside_len < RADIUS * 1.35:
        return False

    a = line_angle(start, end)
    for old_start, old_end in valid_cuts:
        b = line_angle(old_start, old_end)
        diff = abs(a - b)
        diff = min(diff, math.pi - diff)
        if diff < math.radians(10):
            return False

    return True


# ----------------------- RESTAURANT ----------------------------
def draw_background():
    screen.fill(WALL)

    # Wall panels
    for x in range(0, WIDTH, 150):
        pygame.draw.rect(screen, (45, 28, 23), (x, 0, 145, 250))
        pygame.draw.line(screen, (80, 48, 35), (x + 145, 0), (x + 145, 250), 3)

    # Warm wall lights
    for x in (120, 410, 700, 1000):
        pygame.draw.circle(screen, (95, 62, 38), (x, 90), 30)
        pygame.draw.circle(screen, (255, 195, 75), (x, 90), 17)
        pygame.draw.circle(screen, (255, 235, 145), (x, 90), 8)

    # Restaurant sign
    sign = pygame.Rect(360, 28, 400, 90)
    pygame.draw.rect(screen, (32, 20, 16), sign, border_radius=18)
    pygame.draw.rect(screen, GOLD2, sign, 3, border_radius=18)
    t = BIG.render("NONNA'S PIZZERIA", True, GOLD)
    screen.blit(t, t.get_rect(center=sign.center))

    # Wooden counter/table
    pygame.draw.rect(screen, (48, 26, 18), (0, 610, WIDTH, 190))
    for y in range(625, 800, 35):
        pygame.draw.line(screen, WOOD2, (0, y), (WIDTH, y), 2)

    # Table perspective lines
    for x in range(-500, WIDTH + 500, 100):
        pygame.draw.line(screen, (70, 37, 21), (560, 610), (x, 800), 2)

    # Small restaurant plants
    pygame.draw.rect(screen, (65, 35, 20), (80, 520, 35, 90))
    for dx, dy, rr in [(-20, -20, 22), (5, -35, 24), (25, -10, 20)]:
        pygame.draw.circle(screen, (38, 105, 50), (98 + dx, 520 + dy), rr)

    # Menu board
    board = pygame.Rect(900, 145, 220, 180)
    pygame.draw.rect(screen, (30, 20, 15), board, border_radius=10)
    pygame.draw.rect(screen, GOLD2, board, 2, border_radius=10)
    for i, s in enumerate(["TODAY'S SPECIAL", "PIZZA  $8.99", "COKE    $1.99", "FRESH & HOT"]):
        tx = SMALL.render(s, True, GOLD if i == 0 else WHITE)
        screen.blit(tx, (board.x + 15, board.y + 18 + i * 35))


# -------------------------- COKE -------------------------------
def draw_coke():
    # Plate/shadow
    pygame.draw.ellipse(screen, (25, 15, 10), (900, 555, 145, 38))
    pygame.draw.ellipse(screen, (180, 175, 160), (910, 548, 125, 25))

    # Glass
    glass = [(925, 430), (1010, 430), (1000, 555), (938, 555)]
    pygame.draw.polygon(screen, (205, 220, 220), glass)
    pygame.draw.polygon(screen, (50, 20, 15),
                        [(932, 458), (1004, 458), (996, 550), (944, 550)])

    # Coke shine
    pygame.draw.line(screen, (240, 240, 240), (945, 445), (950, 530), 4)
    # Ice cubes
    for x, y in [(955, 470), (982, 485), (965, 515)]:
        pygame.draw.polygon(screen, (205, 225, 230),
                            [(x, y), (x + 18, y + 5), (x + 13, y + 20), (x - 5, y + 15)])

    # Straw
    pygame.draw.line(screen, (225, 55, 45), (978, 430), (1010, 365), 7)
    pygame.draw.line(screen, (245, 225, 190), (975, 430), (1008, 367), 3)

    label = pygame.Rect(930, 485, 72, 43)
    pygame.draw.rect(screen, COKE_RED, label, border_radius=7)
    ct = pygame.font.SysFont("arial", 14, True).render("COKE", True, WHITE)
    screen.blit(ct, ct.get_rect(center=label.center))


# --------------------------- HANDS ------------------------------
def draw_hand(x, y, flip=False, phase=0):
    # Stylized display hand with arm + palm + five fingers.
    sx = -1 if flip else 1

    pygame.draw.ellipse(screen, (95, 55, 35), (x - 50, y + 25, 110, 120))
    pygame.draw.ellipse(screen, (210, 145, 105), (x - 45, y + 10, 100, 105))

    # Fingers
    fingers = [
        (x - 42, y - 50, 22, 72),
        (x - 18, y - 66, 23, 88),
        (x + 7, y - 58, 23, 80),
        (x + 30, y - 38, 21, 60),
    ]

    for fx, fy, fw, fh in fingers:
        pygame.draw.rect(
            screen, (220, 155, 112),
            (fx, fy, fw, fh), border_radius=11
        )

    # Thumb
    pygame.draw.ellipse(screen, (220, 155, 112),
                        (x - 62, y + 5, 60, 27))

    # Nails
    for fx, fy, fw, fh in fingers:
        pygame.draw.ellipse(screen, (245, 205, 180),
                            (fx + 5, fy + 3, fw - 10, 10))

    # Sleeve
    pygame.draw.rect(screen, (35, 55, 80),
                     (x - 60, y + 105, 120, 90),
                     border_radius=25)


# ------------------------ PIZZA HELPERS ------------------------
def angle_in_slice(a, start_a, end_a):
    # Angles are in [0, 2pi).
    a %= math.tau
    start_a %= math.tau
    end_a %= math.tau
    if end_a < start_a:
        end_a += math.tau
    aa = a
    if aa < start_a:
        aa += math.tau
    return start_a <= aa <= end_a


def get_slices():
    if not cut_angles:
        return [(0.0, math.tau)]

    vals = sorted(a % math.tau for a in cut_angles)
    slices = []
    for i, a in enumerate(vals):
        b = vals[(i + 1) % len(vals)]
        if i == len(vals) - 1:
            b += math.tau
        slices.append((a, b))
    return slices


def slice_mid_angle(a, b):
    return ((a + b) / 2) % math.tau


def slice_offset(mid):
    # Each piece moves radially away from the center.
    # More pieces = smaller separation so they remain visible.
    amount = separation_amount
    return (
        math.cos(mid) * amount,
        math.sin(mid) * amount
    )


def make_sector_points(a, b, radius, ox=0, oy=0, steps=30):
    pts = [(int(CX + ox), int(CY + oy))]
    for i in range(steps + 1):
        ang = a + (b - a) * i / steps
        pts.append((
            int(CX + ox + math.cos(ang) * radius),
            int(CY + oy + math.sin(ang) * radius)
        ))
    return pts


def draw_sector_shape(a, b, ox, oy):
    # Drop shadow
    shadow = make_sector_points(a, b, RADIUS + 7, ox + 8, oy + 13)
    pygame.draw.polygon(screen, (25, 13, 8), shadow)

    # 3D bottom crust / thickness
    side1 = make_sector_points(a, b, CRUST_R, ox, oy + 12)
    pygame.draw.polygon(screen, CRUST_DARK, side1)

    # Main crust
    crust = make_sector_points(a, b, CRUST_R, ox, oy)
    pygame.draw.polygon(screen, CRUST, crust)

    # Cheese
    cheese = make_sector_points(a, b, RADIUS, ox, oy - 3)
    pygame.draw.polygon(screen, CHEESE, cheese)

    # Sauce inner area
    sauce = make_sector_points(a, b, RADIUS - 12, ox, oy - 4)
    pygame.draw.polygon(screen, (222, 135, 38), sauce)

    # Cheese center
    inner = make_sector_points(a, b, RADIUS - 20, ox, oy - 5)
    pygame.draw.polygon(screen, CHEESE, inner)

    # Crust highlight
    arc_rect = pygame.Rect(
        CX - RADIUS - 1 + ox, CY - RADIUS - 4 + oy,
        2 * (RADIUS + 1), 2 * (RADIUS + 1)
    )
    pygame.draw.arc(screen, (250, 155, 55), arc_rect,
                    a, b, 5)


def draw_topping(kind, x, y, scale=1.0):
    if kind == "pepperoni":
        r = int(13 * scale)
        pygame.draw.circle(screen, PEPPERONI_DARK, (x + 2, y + 3), r + 2)
        pygame.draw.circle(screen, PEPPERONI, (x, y), r)
        pygame.draw.circle(screen, (230, 65, 45),
                           (x - 4, y - 4), max(2, int(4 * scale)))

    elif kind == "onion":
        pygame.draw.arc(screen, ONION,
                        (x - 12, y - 8, 24, 16), 0.2, 2.8, 4)
        pygame.draw.arc(screen, (190, 165, 190),
                        (x - 9, y - 5, 18, 12), 0.3, 2.6, 3)

    elif kind == "corn":
        pygame.draw.circle(screen, CORN, (x, y), max(4, int(6 * scale)))
        pygame.draw.circle(screen, (255, 240, 100),
                           (x - 2, y - 2), max(1, int(2 * scale)))

    elif kind == "capsicum":
        pygame.draw.rect(screen, CAPSICUM,
                                 (x - 10, y - 4, 20, 8),
                                 border_radius=4)
        pygame.draw.line(screen, (30, 100, 40),
                         (x - 7, y), (x + 7, y), 2)

    elif kind == "mushroom":
        pygame.draw.ellipse(screen, (120, 90, 65),
                            (x - 12, y - 2, 24, 12))
        pygame.draw.arc(screen, MUSHROOM,
                        (x - 12, y - 12, 24, 22), math.pi, math.tau, 6)
        pygame.draw.line(screen, (155, 125, 95),
                         (x - 5, y + 3), (x - 4, y + 10), 3)

    elif kind == "chilli":
        pygame.draw.arc(screen, CHILLI,
                        (x - 15, y - 5, 30, 17), 0.1, 2.9, 3)

    elif kind == "olive":
        pygame.draw.circle(screen, OLIVE, (x, y), max(5, int(8 * scale)))
        pygame.draw.circle(screen, (100, 100, 85),
                           (x - 2, y - 2), max(2, int(3 * scale)))

    elif kind == "cheese":
        pygame.draw.circle(screen, CHEESE_LIGHT,
                           (x, y), max(2, int(4 * scale)))


def draw_pizza():
    slices = get_slices()

    # Each slice gets its own transform, therefore the cut pieces
    # visibly move apart as soon as a cut is accepted.
    for a, b in slices:
        mid = slice_mid_angle(a, b)
        ox, oy = slice_offset(mid)
        draw_sector_shape(a, b, ox, oy)

    # Toppings belong to whichever slice contains their angle.
    for a, r, kind in TOPPINGS:
        chosen = None
        for sa, sb in slices:
            if angle_in_slice(a, sa, sb):
                chosen = (sa, sb)
                break
        if chosen is None:
            continue

        mid = slice_mid_angle(*chosen)
        ox, oy = slice_offset(mid)

        x = int(CX + ox + math.cos(a) * r)
        y = int(CY + oy - 5 + math.sin(a) * r)

        # Don't draw toppings in the crust.
        if r < RADIUS - 12:
            draw_topping(kind, x, y)

    # Strong visible cut gaps.
    if len(slices) > 1:
        for a, b in slices:
            mid = a
            ox, oy = slice_offset(slice_mid_angle(a, b))
            x1 = CX + ox
            y1 = CY + oy
            x2 = CX + ox + math.cos(a) * RADIUS
            y2 = CY + oy + math.sin(a) * RADIUS
            pygame.draw.line(screen, (248, 230, 175),
                             (int(x1), int(y1)), (int(x2), int(y2)), 3)


# -------------------------- KNIFE ------------------------------
def draw_knife(position, start):
    if not start:
        return
    dx = position[0] - start[0]
    dy = position[1] - start[1]
    if dx == 0 and dy == 0:
        return

    angle = math.atan2(dy, dx)
    blade_len = 105
    hx = position[0] - math.cos(angle) * blade_len
    hy = position[1] - math.sin(angle) * blade_len

    pygame.draw.line(screen, (245, 245, 240),
                     position, (hx, hy), 10)
    pygame.draw.line(screen, (170, 175, 180),
                     position, (hx, hy), 4)

    # Handle
    handle_end = (
        hx - math.cos(angle) * 58,
        hy - math.sin(angle) * 58
    )
    pygame.draw.line(screen, (65, 35, 20),
                     (hx, hy), handle_end, 18)
    pygame.draw.circle(screen, (35, 20, 14),
                       (int(handle_end[0]), int(handle_end[1])), 10)


# ---------------------------- CUT ------------------------------
def draw_cut_preview(start, end):
    if not start or not end:
        return
    for x, y in bresenham_line(*start, *end):
        if math.hypot(x - CX, y - CY) <= RADIUS:
            pygame.draw.circle(screen, WHITE, (x, y), 2)


# ---------------------------- UI -------------------------------
def show_message(text, color=WHITE, frames=90):
    global message, message_color, message_timer
    message = text
    message_color = color
    message_timer = frames


def draw_ui():
    # Top bar
    pygame.draw.rect(screen, (24, 16, 13), (0, 0, WIDTH, 145))
    pygame.draw.line(screen, GOLD2, (0, 144), (WIDTH, 144), 3)

    title = TITLE.render("PIZZA SLICE MASTER 3D", True, GOLD)
    screen.blit(title, (25, 18))

    lev = FONT.render(
        f"LEVEL {level}   |   TARGET: {required_cuts + 1} SLICES",
        True, WHITE
    )
    screen.blit(lev, (28, 72))

    # Right information
    score_text = FONT.render(f"SCORE: {score}", True, GOLD)
    screen.blit(score_text, (970, 20))

    pieces = len(get_slices())
    piece_text = SMALL.render(
        f"Pieces: {pieces}/{required_cuts + 1}",
        True, WHITE
    )
    screen.blit(piece_text, (970, 58))

    life_text = SMALL.render(
        "Lives: " + "♥ " * lives,
        True, RED if lives <= 1 else WHITE
    )
    screen.blit(life_text, (970, 85))

    # Bottom instructions
    panel = pygame.Rect(260, 710, 590, 60)
    pygame.draw.rect(screen, (25, 17, 14), panel, border_radius=15)
    pygame.draw.rect(screen, (180, 110, 45), panel, 2, border_radius=15)

    if game_state == "PLAYING":
        txt = SMALL.render(
            "DRAG KNIFE COMPLETELY ACROSS THE PIZZA • CUT • SEPARATE",
            True, WHITE
        )
    elif game_state == "LEVEL_COMPLETE":
        txt = SMALL.render(
            "ALL SLICES SEPARATED! SCORE AWARDED • PRESS ENTER",
            True, GREEN
        )
    else:
        txt = SMALL.render(
            "GAME OVER • PRESS R TO RESTART",
            True, RED
        )
    screen.blit(txt, txt.get_rect(center=panel.center))

    # Topping legend
    legend = [
        ("ONION", ONION), ("CORN", CORN), ("CHEESE", CHEESE_LIGHT),
        ("CAPSICUM", CAPSICUM), ("MUSHROOM", MUSHROOM),
        ("CHILLI", CHILLI), ("OLIVE", OLIVE)
    ]
    x = 25
    for name, col in legend:
        pygame.draw.circle(screen, col, (x + 7, 695), 6)
        t = TINY.render(name, True, (225, 220, 210))
        screen.blit(t, (x + 18, 688))
        x += t.get_width() + 35


# ------------------------- LEVEL FLOW --------------------------
def reset_level():
    global valid_cuts, cut_angles, lives, game_state
    global separation_amount, target_separation

    valid_cuts.clear()
    cut_angles.clear()
    separation_amount = 0
    target_separation = 0
    lives -= 1

    if lives <= 0:
        game_state = "GAME_OVER"
    else:
        show_message("IMPROPER CUT! TRY AGAIN!", RED)


def add_valid_cut(start, end):
    global target_separation

    a = line_angle(start, end)

    valid_cuts.append((start, end))
    cut_angles.append(a)

    # Separation happens immediately.
    # More cuts -> pieces need less movement to fit on screen.
    target_separation = min(46, 18 + len(cut_angles) * 5)

    show_message("PERFECT CUT! SLICES SEPARATED!", GREEN)

    # IMPORTANT:
    # Do NOT score here.
    # Score only after ALL slices have been created and separated.
    if len(get_slices()) == required_cuts + 1:
        show_message("ALL SLICES SEPARATED! +500 BONUS!", GOLD, 120)
        global score_awarded_for_level, score
        score += 500
        score_awarded_for_level = True
        game_state = "LEVEL_COMPLETE"


def next_level():
    global level, required_cuts, valid_cuts, cut_angles
    global game_state, score_awarded_for_level
    global separation_amount, target_separation

    level += 1
    required_cuts = min(8, level + 3)
    valid_cuts = []
    cut_angles = []
    separation_amount = 0
    target_separation = 0
    score_awarded_for_level = False
    game_state = "PLAYING"
    show_message(
        f"LEVEL {level}: MAKE {required_cuts} CUTS!",
        GOLD
    )


def draw_level_complete():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(280, 245, 640, 270)
    pygame.draw.rect(screen, (40, 25, 18), box, border_radius=25)
    pygame.draw.rect(screen, GOLD2, box, 4, border_radius=25)

    t = BIG.render("LEVEL COMPLETE!", True, GOLD)
    screen.blit(t, t.get_rect(center=(600, 305)))

    s = FONT.render("ALL SLICES ARE SEPARATED", True, GREEN)
    screen.blit(s, s.get_rect(center=(600, 360)))

    b = FONT.render("+500 SCORE BONUS", True, WHITE)
    screen.blit(b, b.get_rect(center=(600, 405)))

    e = SMALL.render("PRESS ENTER FOR NEXT LEVEL", True, WHITE)
    screen.blit(e, e.get_rect(center=(600, 470)))


def draw_game_over():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 205))
    screen.blit(overlay, (0, 0))

    t = BIG.render("GAME OVER", True, RED)
    screen.blit(t, t.get_rect(center=(600, 315)))

    s = FONT.render(f"FINAL SCORE: {score}", True, GOLD)
    screen.blit(s, s.get_rect(center=(600, 370)))

    r = SMALL.render("PRESS R TO RESTART", True, WHITE)
    screen.blit(r, r.get_rect(center=(600, 430)))


# -------------------------- UPDATE -----------------------------
def update_animation():
    global separation_amount

    if separation_amount < target_separation:
        separation_amount = min(
            target_separation,
            separation_amount + separation_speed
        )
    elif separation_amount > target_separation:
        separation_amount = max(
            target_separation,
            separation_amount - separation_speed
        )


# -------------------------- MAIN LOOP --------------------------
running = True

while running:
    dt = clock.tick(FPS)

    # Background restaurant
    draw_background()

    # Main game scene
    draw_pizza()
    draw_coke()

    # Display hands at the serving counter.
    phase = pygame.time.get_ticks() / 350.0
    hand_y = 620 + int(math.sin(phase) * 3)
    draw_hand(190, hand_y, False, phase)
    draw_hand(1045, hand_y + 5, True, phase)

    # Knife preview
    if dragging and knife_start and knife_pos:
        draw_cut_preview(knife_start, knife_pos)
        draw_knife(knife_pos, knife_start)

    draw_ui()

    # Message
    if message_timer > 0:
        m = FONT.render(message, True, message_color)
        screen.blit(m, m.get_rect(center=(WIDTH // 2, 175)))
        message_timer -= 1

    # Animate pieces
    update_animation()

    # ---------------- EVENTS ----------------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and game_state == "PLAYING":
                knife_start = event.pos
                knife_pos = event.pos
                dragging = True

        elif event.type == pygame.MOUSEMOTION:
            if dragging:
                knife_pos = event.pos

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and dragging:
                knife_end = event.pos
                dragging = False

                if valid_cut(knife_start, knife_end):
                    add_valid_cut(knife_start, knife_end)
                else:
                    reset_level()

                knife_start = None
                knife_pos = None

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and game_state == "LEVEL_COMPLETE":
                next_level()

            elif event.key == pygame.K_r and game_state == "GAME_OVER":
                level = 1
                required_cuts = 4
                valid_cuts = []
                cut_angles = []
                lives = 3
                score = 0
                game_state = "PLAYING"
                separation_amount = 0
                target_separation = 0
                score_awarded_for_level = False
                show_message("WELCOME BACK! MAKE 4 CUTS!", GOLD)

            elif event.key == pygame.K_ESCAPE:
                running = False

    # Overlays
    if game_state == "LEVEL_COMPLETE":
        draw_level_complete()
    elif game_state == "GAME_OVER":
        draw_game_over()

    pygame.display.flip()

pygame.quit()
