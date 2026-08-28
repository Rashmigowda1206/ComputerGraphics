import pygame
import math

pygame.init()

screen = pygame.display.set_mode((800, 650))
pygame.display.set_caption("NEXORA - Technology Logo")

# Colors
BG = (8, 12, 30)
BLUE = (0, 170, 255)
CYAN = (0, 240, 255)
PURPLE = (150, 70, 255)
WHITE = (240, 250, 255)
GREEN = (50, 255, 180)

running = True

while running:

    screen.fill(BG)

    # ---------------- OUTER CIRCLE ----------------
    pygame.draw.circle(screen, BLUE, (400, 320), 210, 5)
    pygame.draw.circle(screen, PURPLE, (400, 320), 190, 2)

    # ---------------- ELLIPSE ORBIT ----------------
    pygame.draw.ellipse(screen, CYAN, (210, 245, 380, 150), 5)
    pygame.draw.ellipse(screen, PURPLE, (250, 175, 300, 290), 3)

    # ---------------- CPU RECTANGLE ----------------
    pygame.draw.rect(screen, WHITE, (300, 220, 200, 200), 5)
    pygame.draw.rect(screen, BLUE, (320, 240, 160, 160), 5)

    # ---------------- AI TRIANGLE ----------------
    pygame.draw.polygon(
        screen,
        GREEN,
        [(400, 270), (355, 360), (445, 360)]
    )

    # Triangle inner design
    pygame.draw.line(screen, BG, (400, 295), (380, 340), 4)
    pygame.draw.line(screen, BG, (400, 295), (420, 340), 4)
    pygame.draw.line(screen, BG, (380, 340), (420, 340), 4)

    # ---------------- CIRCUIT LINES ----------------

    # Left
    for y in [260, 300, 340, 380]:
        pygame.draw.line(screen, CYAN, (300, y), (250, y), 5)
        pygame.draw.circle(screen, CYAN, (240, y), 7)

    # Right
    for y in [260, 300, 340, 380]:
        pygame.draw.line(screen, CYAN, (500, y), (550, y), 5)
        pygame.draw.circle(screen, CYAN, (560, y), 7)

    # Top
    for x in [340, 380, 420, 460]:
        pygame.draw.line(screen, PURPLE, (x, 220), (x, 170), 5)
        pygame.draw.circle(screen, PURPLE, (x, 160), 7)

    # Bottom
    for x in [340, 380, 420, 460]:
        pygame.draw.line(screen, PURPLE, (x, 420), (x, 470), 5)
        pygame.draw.circle(screen, PURPLE, (x, 480), 7)

    # ---------------- GLOWING CORE ----------------
    pygame.draw.circle(screen, CYAN, (400, 320), 12)
    pygame.draw.circle(screen, WHITE, (400, 320), 5)

    # ---------------- TEXT ----------------
    font = pygame.font.SysFont("Arial", 42, bold=True)
    small = pygame.font.SysFont("Arial", 18)

    title = font.render("NEXORA", True, WHITE)
    subtitle = small.render("AI • COMPUTING • INNOVATION", True, CYAN)

    screen.blit(title, (330, 530))
    screen.blit(subtitle, (290, 575))

    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

pygame.quit()