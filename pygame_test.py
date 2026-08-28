import pygame
import sys

pygame.init()

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Single Line: y = 2x + 1")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)

origin_x = 400
origin_y = 300
scale = 40

running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(WHITE)

    # X-axis
    pygame.draw.line(
        screen, BLACK,
        (0, origin_y),
        (WIDTH, origin_y), 2
    )

    # Y-axis
    pygame.draw.line(
        screen, BLACK,
        (origin_x, 0),
        (origin_x, HEIGHT), 2
    )

    # Draw y = 2x + 1
    points = []

    for x in range(-10, 11):

        y = 2 * x + 1

        screen_x = origin_x + x * scale
        screen_y = origin_y - y * scale

        points.append((screen_x, screen_y))

    pygame.draw.lines(
        screen, BLUE,
        False, points, 3
    )

    pygame.display.flip()

pygame.quit()
sys.exit()