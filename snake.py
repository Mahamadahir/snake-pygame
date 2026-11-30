"""A small Snake game in pygame.

Controls: arrow keys or WASD to move, P to pause, R to restart, Esc to quit.
"""
import random
import sys

import pygame

CELL = 20
COLS, ROWS = 30, 24
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
FPS_START = 8
FPS_MAX = 20

BG = (20, 20, 28)
GRID = (30, 30, 40)
SNAKE_HEAD = (90, 220, 120)
SNAKE_BODY = (60, 170, 90)
FOOD = (230, 80, 80)
TEXT = (235, 235, 235)

DIRECTIONS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.pending = []  # queued turns, so quick key presses aren't lost
        self.score = 0
        self.alive = True
        self.paused = False
        self.food = self.place_food()

    def place_food(self):
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in self.snake]
        return random.choice(free) if free else None

    def turn(self, new_dir):
        last = self.pending[-1] if self.pending else self.direction
        # Ignore reversing into yourself or repeating the same direction.
        if new_dir != last and new_dir != (-last[0], -last[1]) and len(self.pending) < 3:
            self.pending.append(new_dir)

    def step(self):
        if not self.alive or self.paused:
            return
        if self.pending:
            self.direction = self.pending.pop(0)
        hx, hy = self.snake[0]
        dx, dy = self.direction
        head = (hx + dx, hy + dy)

        hit_wall = not (0 <= head[0] < COLS and 0 <= head[1] < ROWS)
        eating = head == self.food
        # The tail moves away this tick unless we're eating, so it's safe to enter.
        body = self.snake if eating else self.snake[:-1]
        if hit_wall or head in body:
            self.alive = False
            return

        self.snake.insert(0, head)
        if eating:
            self.score += 1
            self.food = self.place_food()
            if self.food is None:  # board full: you win
                self.alive = False
        else:
            self.snake.pop()

    @property
    def speed(self):
        return min(FPS_START + self.score // 3, FPS_MAX)


def draw_cell(surface, pos, colour, inset=1):
    x, y = pos
    rect = pygame.Rect(x * CELL + inset, y * CELL + inset,
                       CELL - 2 * inset, CELL - 2 * inset)
    pygame.draw.rect(surface, colour, rect, border_radius=4)


def draw_centered(surface, font, text, y):
    img = font.render(text, True, TEXT)
    surface.blit(img, img.get_rect(center=(WIDTH // 2, y)))


def draw(screen, game, font, big_font):
    screen.fill(BG)
    for x in range(0, WIDTH, CELL):
        pygame.draw.line(screen, GRID, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL):
        pygame.draw.line(screen, GRID, (0, y), (WIDTH, y))

    if game.food:
        draw_cell(screen, game.food, FOOD, inset=3)
    for i, segment in enumerate(game.snake):
        draw_cell(screen, segment, SNAKE_HEAD if i == 0 else SNAKE_BODY)

    screen.blit(font.render(f"Score: {game.score}", True, TEXT), (10, 8))

    if not game.alive:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))
        title = "You win!" if game.food is None else "Game over"
        draw_centered(screen, big_font, title, HEIGHT // 2 - 30)
        draw_centered(screen, font, f"Score: {game.score}", HEIGHT // 2 + 15)
        draw_centered(screen, font, "R to restart  |  Esc to quit", HEIGHT // 2 + 45)
    elif game.paused:
        draw_centered(screen, big_font, "Paused", HEIGHT // 2)

    pygame.display.flip()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 28)
    big_font = pygame.font.SysFont(None, 56)
    game = Game()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_p and game.alive:
                    game.paused = not game.paused
                elif event.key in DIRECTIONS:
                    game.turn(DIRECTIONS[event.key])

        game.step()
        draw(screen, game, font, big_font)
        clock.tick(game.speed)


if __name__ == "__main__":
    main()
