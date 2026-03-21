import pygame
import sys

# Настройки экрана
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 40
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (107, 140, 255)
BRICK_RED = (200, 50, 50)
GOLD = (255, 215, 0)
GRASS_GREEN = (34, 139, 34)
BROWN = (139, 69, 19)
CLOUD_WHITE = (240, 240, 240)

# --- РЕДАКТОР УРОВНЯ ---
# P = Игрок, # = Блок, - = Земля, E = Враг, C = Монета, F = Флаг, K = Замок, . = Пусто
LEVEL_DATA = [
    "..........................................................................................",
    "..........................................................................................",
    "..........................................................................................",
    "..........................................................................................",
    ".........................####.............................................................",
    "..........................................................................................",
    "..........................................................................................",
    ".........CCCC..........CCCCCC......................................................F......",
    "........######........#######.........................................C.C.C...............",
    "...................................#######...........C.C.C..........########..............",
    "....P.....E....#..E.....C..C.#................#...E.....E...#..........................K..",
    "------------------------------------------------------------------------------------------",
    "------------------------------------------------------------------------------------------"
]


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((32, 40))
        self.image.fill((255, 0, 0))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.score = 0
        self.lives = 3

    def update(self, platforms):
        self.vel_y += 0.8  # Гравитация

        # Горизонтальное движение
        self.rect.x += self.vel_x
        self.collide(platforms, True)

        # Вертикальное движение
        self.rect.y += self.vel_y
        self.on_ground = False
        self.collide(platforms, False)

        if self.rect.top > SCREEN_HEIGHT:
            self.lives -= 1
            return True  # Упал
        return False

    def collide(self, platforms, horizontal):
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if horizontal:
                    if self.vel_x > 0: self.rect.right = p.rect.left
                    if self.vel_x < 0: self.rect.left = p.rect.right
                else:
                    if self.vel_y > 0:
                        self.rect.bottom = p.rect.top
                        self.on_ground = True
                        self.vel_y = 0
                    if self.vel_y < 0:
                        self.rect.top = p.rect.bottom
                        self.vel_y = 0


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.image.fill((139, 69, 19))
        pygame.draw.rect(self.image, WHITE, (5, 5, 5, 5))
        pygame.draw.rect(self.image, WHITE, (22, 5, 5, 5))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.direction = 1
        self.speed = 2
        self.vel_y = 0

    def update(self, platforms):
        self.vel_y += 0.8
        self.rect.y += self.vel_y

        # Гравитация для врага
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vel_y > 0:
                    self.rect.bottom = p.rect.top
                    self.vel_y = 0

        # Движение и разворот об стены
        self.rect.x += self.speed * self.direction
        for p in platforms:
            if self.rect.colliderect(p.rect):
                self.direction *= -1
                if self.direction > 0:
                    self.rect.left = p.rect.right
                else:
                    self.rect.right = p.rect.left


class Block(pygame.sprite.Sprite):
    def __init__(self, x, y, type):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        if type == "#":
            self.image.fill(BRICK_RED)
            pygame.draw.rect(self.image, BLACK, (0, 0, TILE_SIZE, TILE_SIZE), 2)
        else:
            self.image.fill(BROWN)
            pygame.draw.rect(self.image, GRASS_GREEN, (0, 0, TILE_SIZE, 8))
        self.rect = self.image.get_rect(topleft=(x, y))


class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (10, 10), 10)
        self.rect = self.image.get_rect(center=(x + TILE_SIZE // 2, y + TILE_SIZE // 2))


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Марио: Ручной Уровень")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.reset_game()

    def reset_game(self):
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.goal = pygame.sprite.Group()
        self.camera_x = 0
        self.state = "MENU"
        self.load_level()

    def load_level(self):
        for row_index, row in enumerate(LEVEL_DATA):
            for col_index, char in enumerate(row):
                x, y = col_index * TILE_SIZE, row_index * TILE_SIZE
                if char in ["#", "-"]:
                    b = Block(x, y, char)
                    self.platforms.add(b)
                    self.all_sprites.add(b)
                elif char == "P":
                    self.player = Player(x, y)
                elif char == "E":
                    e = Enemy(x, y)
                    self.enemies.add(e)
                    self.all_sprites.add(e)
                elif char == "C":
                    c = Coin(x, y)
                    self.coins.add(c)
                    self.all_sprites.add(c)
                elif char == "F":
                    self.flag_rect = pygame.Rect(x, y, 10, TILE_SIZE * 3)
                elif char == "K":
                    self.castle_rect = pygame.Rect(x, y, 120, 120)

    def draw_text(self, text, y_off, color=WHITE, size="big"):
        f = pygame.font.SysFont("Arial", 50 if size == "big" else 25, bold=True)
        img = f.render(text, True, color)
        rect = img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_off))
        self.screen.blit(img, rect)

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if self.state == "MENU" and event.key == pygame.K_SPACE:
                        self.state = "PLAYING"
                    if self.state in ["WIN", "LOSE"] and event.key == pygame.K_r:
                        self.reset_game()
                        self.state = "PLAYING"
                    if self.state == "PLAYING" and event.key in [pygame.K_SPACE, pygame.K_UP]:
                        if self.player.on_ground: self.player.vel_y = -16

            if self.state == "PLAYING":
                keys = pygame.key.get_pressed()
                self.player.vel_x = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 6

                if self.player.update(self.platforms):
                    if self.player.lives <= 0:
                        self.state = "LOSE"
                    else:
                        self.player.rect.x -= 200
                        self.player.rect.y = 100

                self.enemies.update(self.platforms)

                # Камера
                if self.player.rect.x > SCREEN_WIDTH // 2:
                    self.camera_x = self.player.rect.x - SCREEN_WIDTH // 2

                # Столкновения
                if pygame.sprite.spritecollide(self.player, self.coins, True):
                    self.player.score += 100

                e_hit = pygame.sprite.spritecollide(self.player, self.enemies, False)
                for e in e_hit:
                    if self.player.vel_y > 0 and self.player.rect.bottom < e.rect.centery:
                        e.kill()
                        self.player.vel_y = -10
                        self.player.score += 500
                    else:
                        self.player.lives -= 1
                        if self.player.lives <= 0:
                            self.state = "LOSE"
                        else:
                            self.player.rect.x -= 100
                            self.player.vel_y = -5

                if self.player.rect.colliderect(self.castle_rect):
                    self.state = "WIN"

            # Отрисовка
            self.screen.fill(SKY_BLUE)

            if self.state == "MENU":
                self.draw_text("SUPER MARIO PYGAME", -50, GOLD)
                self.draw_text("SPACE чтобы начать", 50, WHITE, "small")

            elif self.state == "PLAYING":
                # Спрайты
                for s in self.all_sprites:
                    self.screen.blit(s.image, (s.rect.x - self.camera_x, s.rect.y))
                # Флаг и Замок
                pygame.draw.rect(self.screen, BLACK, (self.flag_rect.x - self.camera_x, self.flag_rect.y, 5, 200))
                pygame.draw.rect(self.screen, (100, 100, 100),
                                 (self.castle_rect.x - self.camera_x, self.castle_rect.y, 100, 100))
                # Игрок
                self.screen.blit(self.player.image, (self.player.rect.x - self.camera_x, self.player.rect.y))
                # HUD
                score_txt = self.font.render(f"Очки: {self.player.score}  Жизни: {self.player.lives}", True, WHITE)
                self.screen.blit(score_txt, (20, 20))

            elif self.state == "WIN":
                self.draw_text("ВЫ ПОБЕДИЛИ!", -50, GOLD)
                self.draw_text(f"Счет: {self.player.score}. Нажмите R", 50, WHITE, "small")

            elif self.state == "LOSE":
                self.draw_text("ИГРА ОКОНЧЕНА", -50, (255, 50, 50))
                self.draw_text("Нажмите R для рестарта", 50, WHITE, "small")

            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    Game().run()