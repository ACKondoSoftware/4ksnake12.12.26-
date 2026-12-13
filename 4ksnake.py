#!python3
"""Snake — single-file pygame snake.

Arrows / WASD to steer, R to restart, Esc to quit.
"""
from __future__ import annotations

import random
import sys

try:
    import pygame
except ImportError:
    print("Snake requires pygame or pygame-ce (pip install pygame-ce).", file=sys.stderr)
    raise SystemExit(1)

FPS = 60
CELL = 24
GRID_W = 28
GRID_H = 20
HUD_H = 40
WIN_W = GRID_W * CELL
WIN_H = GRID_H * CELL + HUD_H
MOVE_EVERY = 7  # frames per snake step (60 / 7 is about 8.5 steps per second)

BG = (14, 16, 24)
GRID_LINE = (22, 26, 38)
SNAKE_HEAD = (125, 255, 185)
SNAKE_BODY = (40, 190, 120)
FOOD = (255, 90, 90)
TEXT = (235, 240, 255)
DIM = (150, 175, 210)

DIRS = {
    pygame.K_UP: (0, -1),
    pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_d: (1, 0),
}


class SnakeGame:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        pygame.display.set_caption("Snake")
        self.clock = pygame.time.Clock()
        self.font_md = pygame.font.SysFont("menlo", 18, bold=True) or pygame.font.Font(None, 24)
        self.font_lg = pygame.font.SysFont("menlo", 36, bold=True) or pygame.font.Font(None, 48)
        self.font_sm = pygame.font.SysFont("menlo", 14) or pygame.font.Font(None, 18)
        self.high = 0
        self.reset()

    def reset(self) -> None:
        cx, cy = GRID_W // 2, GRID_H // 2
        self.body: list[tuple[int, int]] = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.dir = (1, 0)
        self.next_dir = (1, 0)
        self.score = 0
        self.timer = 0
        self.over = False
        self.message = ""
        self.food = self._spawn_food()

    def _spawn_food(self) -> tuple[int, int] | None:
        free = [(x, y) for x in range(GRID_W) for y in range(GRID_H) if (x, y) not in self.body]
        return random.choice(free) if free else None

    def _end(self, message: str) -> None:
        self.over = True
        self.message = message
        self.high = max(self.high, self.score)

    def _step(self) -> None:
        self.dir = self.next_dir
        hx, hy = self.body[0]
        dx, dy = self.dir
        head = (hx + dx, hy + dy)

        if not (0 <= head[0] < GRID_W and 0 <= head[1] < GRID_H):
            self._end("GAME OVER")
            return

        # The tail moves away this step unless we eat, so it is not a blocker then.
        ate = head == self.food
        blockers = self.body if ate else self.body[:-1]
        if head in blockers:
            self._end("GAME OVER")
            return

        self.body.insert(0, head)
        if ate:
            self.score += 10
            self.food = self._spawn_food()
            if self.food is None:
                self._end("YOU WIN")
        else:
            self.body.pop()

    def _turn(self, d: tuple[int, int]) -> None:
        # Refuse a reversal into your own neck, measured against the current heading.
        if d != (-self.dir[0], -self.dir[1]):
            self.next_dir = d

    def _cell_rect(self, x: int, y: int, inset: int = 1) -> pygame.Rect:
        return pygame.Rect(x * CELL + inset, HUD_H + y * CELL + inset, CELL - 2 * inset, CELL - 2 * inset)

    def draw(self) -> None:
        self.screen.fill(BG)

        hud = self.font_md.render(f"SCORE {self.score:04d}    HIGH {self.high:04d}", True, TEXT)
        self.screen.blit(hud, (12, 10))

        for gx in range(1, GRID_W):
            pygame.draw.line(self.screen, GRID_LINE, (gx * CELL, HUD_H), (gx * CELL, WIN_H))
        for gy in range(GRID_H + 1):
            y = HUD_H + gy * CELL
            if gy:
                pygame.draw.line(self.screen, GRID_LINE, (0, y), (WIN_W, y))

        if self.food is not None:
            fx, fy = self.food
            pygame.draw.circle(self.screen, FOOD, self._cell_rect(fx, fy, 4).center, CELL // 2 - 4)

        for i, (x, y) in enumerate(self.body):
            color = SNAKE_HEAD if i == 0 else SNAKE_BODY
            pygame.draw.rect(self.screen, color, self._cell_rect(x, y), border_radius=6)

        if self.over:
            veil = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
            veil.fill((8, 10, 18, 185))
            self.screen.blit(veil, (0, 0))
            title = self.font_lg.render(self.message, True, (255, 95, 95) if self.message == "GAME OVER" else (110, 255, 165))
            score = self.font_md.render(f"FINAL SCORE: {self.score:04d}", True, TEXT)
            hint = self.font_sm.render("R to restart  |  Esc to quit", True, DIM)
            cy = WIN_H // 2
            self.screen.blit(title, (WIN_W // 2 - title.get_width() // 2, cy - 60))
            self.screen.blit(score, (WIN_W // 2 - score.get_width() // 2, cy - 4))
            self.screen.blit(hint, (WIN_W // 2 - hint.get_width() // 2, cy + 36))

    def run(self) -> None:
        while True:
            self.clock.tick(FPS)
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    return
                if ev.type != pygame.KEYDOWN:
                    continue
                if ev.key == pygame.K_ESCAPE:
                    return
                if ev.key == pygame.K_r:
                    self.reset()
                elif ev.key in DIRS and not self.over:
                    self._turn(DIRS[ev.key])

            if not self.over:
                self.timer += 1
                if self.timer >= MOVE_EVERY:
                    self.timer = 0
                    self._step()

            self.draw()
            pygame.display.flip()


def main() -> int:
    game = SnakeGame()
    try:
        game.run()
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
