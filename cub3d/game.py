import pygame

from .parser import parse_scene
from .player import Player
from .renderer import HEIGHT, WIDTH, draw_frame, draw_minimap
from .scene import Scene
from .textures import load_textures

PygameError = pygame.error

MAX_FRAME_TIME = 0.05
FPS = 60


class Game:
    def __init__(self, scene: Scene, width: int = WIDTH, height: int = HEIGHT) -> None:
        self.scene = scene
        self.width = width
        self.height = height
        self.player = Player.from_spawn(scene.spawn)
        self.screen = pygame.display.set_mode((width, height))
        self.clock = pygame.time.Clock()
        pygame.display.set_caption("cub3d")
        self.textures = load_textures(scene)
        self.shading = True
        self.running = True

    def run(self) -> None:
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, MAX_FRAME_TIME)
            self.handle_events()
            self.update(dt)
            draw_frame(self.screen, self.scene, self.player, self.textures, self.shading)
            draw_minimap(self.screen, self.scene, self.player)
            pygame.display.flip()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_f:
                self.shading = not self.shading

    def update(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        forward = float(keys[pygame.K_w] or keys[pygame.K_UP]) - float(
            keys[pygame.K_s] or keys[pygame.K_DOWN]
        )
        right = float(keys[pygame.K_d]) - float(keys[pygame.K_a])
        turn = float(keys[pygame.K_RIGHT]) - float(keys[pygame.K_LEFT])
        self.player.move(dt, self.scene, forward, right, turn)


def run_game(scene: Scene) -> None:
    Game(scene).run()


__all__ = ["Game", "parse_scene", "run_game"]
