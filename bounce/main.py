from settings import *
from sprites import *
from buttons import Button
from menu import Home
from credits import Credits
from utils import resource_path, get_saved_path

class Game:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Bounces")
        self.clock = pygame.time.Clock()
        self.running: bool = True
        self.all_sprites = pygame.sprite.Group()
        self.gap_sprites = pygame.sprite.Group()
        self.tile_sprites = pygame.sprite.Group()
        self.rock_sprites = pygame.sprite.Group()
        self.launcher_sprites = pygame.sprite.Group()
        self.font = pygame.font.Font(None, 60)
        self.is_button = False
        self.portal_index = 0
        self.json_path = get_saved_path(join("data", "finished.json"))
        self.timer = 0
        self.load_mode()
        self.load_home_menu()

    def load_current(self):
        self.state = "game"
        self.load_mode()
        self.load_level()

    def load_home_menu(self):
        self.home = Home(self.load_current, self.mode)
        self.state = "home"

    def load_mode(self):
        with open(self.json_path, "r") as fp:
            data = json.load(fp)
            self.level, self.max_level, self.mode, self.end = data.values()

    def load_level(self):
        self.is_button = False
        if hasattr(self, "ball"):
            del self.ball
        self.portal_index = 0
        for sprite in self.all_sprites:
            sprite.kill()
        level = LEVEL_DATA[str(self.level)]
        self.load_grid(level["cols"], level["rows"])
        self.load_gaps(level["gaps"])
        self.load_rocks(level["rocks"])
        self.load_launchers(level["launchers"])
        self.load_portals(level["portals"])
        self.load_ball(level["ball start"], level["end goal"])

    def load_grid(self, COLS, ROWS) -> None:
        div_col, mod_col = divmod(COLS, 2)
        div_row, mod_row = divmod(ROWS, 2)
        start_x = WIDTH / 2 - (TILE_SIZE / 2 + div_col * (TILE_SIZE + GAP_SIZE)) if mod_col == 1 else WIDTH / 2 - ((TILE_SIZE + GAP_SIZE) * div_col - GAP_SIZE / 2)
        start_y = HEIGHT / 2 - (TILE_SIZE / 2 + div_row * (TILE_SIZE + GAP_SIZE)) if mod_row == 1 else HEIGHT / 2 - ((TILE_SIZE + GAP_SIZE) * div_row - GAP_SIZE / 2)
        for col in range(COLS):
            for row in range(ROWS):
                Tile((start_x + col * (TILE_SIZE + GAP_SIZE), start_y + 50 + row * (TILE_SIZE + GAP_SIZE)), (self.all_sprites, self.tile_sprites), self.mode)
        tile_centers = [tile.rect.center for tile in self.tile_sprites]
        tile_x = sorted(list({tile[0] for tile in tile_centers}))
        tile_y = sorted(list({tile[1] for tile in tile_centers}))
        self.tiles = [tile_x, tile_y]

    def load_gaps(self, gaps):
        for (x1, y1), (x2, y2) in gaps:
            orientation = "horizontal" if x1 == x2 else "vertical"
            if orientation == "vertical":
                x = (self.tiles[0][x1] + self.tiles[0][x2]) / 2
                y = self.tiles[1][y1]
            elif orientation == "horizontal":
                x = self.tiles[0][x1]
                y = (self.tiles[1][y1] + self.tiles[1][y2]) / 2
            size = (TILE_SIZE, GAP_SIZE + 30) if orientation == "horizontal" else (GAP_SIZE + 30, TILE_SIZE)
            Gap(size, (x, y), (self.all_sprites, self.gap_sprites), self.mode)
        self.gaps = [gap.rect.center for gap in self.gap_sprites]
        tile_x, tile_y = self.tiles
        for tx in tile_x:
            for ty in tile_y:
                check_x = tx + (TILE_SIZE + GAP_SIZE) / 2
                check_y = ty + (TILE_SIZE + GAP_SIZE) / 2
                offsets = [(0, 1), (0, -1), (-1, 0), (1, 0)]
                gap = 0
                for dx, dy in offsets:
                    gx = check_x + ((TILE_SIZE + GAP_SIZE) / 2) * dx
                    gy = check_y + ((TILE_SIZE + GAP_SIZE) / 2) * dy
                    if (gx, gy) in self.gaps:
                        gap += 1
                if gap == 4:
                    SmallGap((check_x, check_y), self.all_sprites, self.mode)

    def load_rocks(self, rocks):
        for x, y in rocks:
            x_pos = self.tiles[0][x]
            y_pos = self.tiles[1][y]
            Rock((x_pos, y_pos), (self.all_sprites, self.rock_sprites), self.mode)
        self.rocks = [rock.rect.center for rock in self.rock_sprites]

    def load_launchers(self, launchers):
        for x, y in launchers:
            x_pos = self.tiles[0][x]
            y_pos = self.tiles[1][y]
            Launcher((x_pos, y_pos), (self.all_sprites, self.launcher_sprites), self.mode)
        self.launchers = [launcher.rect.center for launcher in self.launcher_sprites]

    def load_portals(self, portals):
        self.portals = []
        for (x1, y1), (x2, y2) in portals:
            pos1 = (self.tiles[0][x1], self.tiles[1][y1])
            pos2 = (self.tiles[0][x2], self.tiles[1][y2])
            p1 = Portal(pos1, self.all_sprites, self.portal_index, self.mode)
            p2 = Portal(pos2, self.all_sprites, self.portal_index, self.mode)
            self.portals.append([[x1, y1], [x2, y2]])
            self.portal_index += 1

    def load_ball(self, ball_pos, end):
        ex, ey = end
        ex_pos = self.tiles[0][ex]
        ey_pos = self.tiles[1][ey]
        Goal((ex_pos, ey_pos), self.all_sprites, self.mode)
        x, y = ball_pos
        x_pos = self.tiles[0][x]
        y_pos = self.tiles[1][y]
        self.ball = Ball((x_pos, y_pos), self.all_sprites, self.tiles, self.gaps, self.rocks, self.launchers, end, self.portals, self.mode)

    def next_level(self):
        self.level += 1
        if self.level >= self.max_level:
            self.max_level = self.level
            self.store()
        if self.level <= NUM_LEVELS:
            self.load_level()
    
    def change_level(self, amount):
        self.level += amount
        if self.level < 1:
            self.level = 1
        elif self.level > NUM_LEVELS:
            self.level = NUM_LEVELS
        self.load_level()

    def load_credits(self):
        self.state = "credits"
        self.end = True
        self.timer = pygame.time.get_ticks()
        self.credits = Credits()

    def main_loop(self) -> None:
        while self.running:
            if self.state == "game":
                if not hasattr(self, "reset"):
                    bs = (100, 40)
                    pos = tuple([i/2 + 20 for i in bs])
                    self.reset = Button(bs, pos, "Reset", self.all_sprites, self.load_level, self.mode)
                if not hasattr(self, "homebutton"):
                    bs = (100, 40)
                    pos = [i/2 + 20 for i in bs]
                    pos[0] = WIDTH - pos[0]
                    pos = tuple(pos)
                    self.homebutton = Button(bs, pos, "Home", self.all_sprites, self.load_home_menu, self.mode)
                if not hasattr(self, "back"):
                    bs = (100, 40)
                    pos = [i/2 + 20 for i in bs]
                    pos[1] += 60
                    pos = tuple(pos)
                    self.back = Button(bs, pos, "< Back", self.all_sprites, self.change_level, self.mode, args=-1)
                    if self.level == 1:
                        self.back.kill()
                if not hasattr(self, "nextbutton"):
                    bs = (100, 40)
                    pos = [i/2 + 20 for i in bs]
                    pos[0] = WIDTH - pos[0]
                    pos[1] += 60
                    pos = tuple(pos)
                    self.nextbutton = Button(bs, pos, "Next >", self.all_sprites, self.change_level, self.mode, args=1)
                    if self.level >= self.max_level:
                        self.nextbutton.kill()
                if not self.ball.win:
                    if not self.reset.alive():
                        del self.reset
                    if not self.homebutton.alive():
                        del self.homebutton
                    if not self.nextbutton.alive():
                        del self.nextbutton
                    if not self.back.alive():
                        del self.back
                if self.ball.win:
                    self.reset.kill()
                    self.homebutton.kill()
                    self.nextbutton.kill()
                    self.back.kill()
            dt: float = self.clock.tick(FRAMERATE) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.screen.fill(COLORS[self.mode]["black"] if self.state == "credits" else COLORS[self.mode]["background"])
            if self.state == "credits":
                if pygame.time.get_ticks() - 400 >= self.timer:
                    text = self.font.render("Credits", True, COLORS["dark"]["text"])
                    font_rect = text.get_frect(center=(WIDTH / 2, HEIGHT / 16))
                    self.screen.blit(text, font_rect)
                    text = self.font.render("Made by Loïc Lejarraga", True, COLORS["dark"]["text"])
                    font_rect = text.get_frect(center=(WIDTH / 2, HEIGHT / 2))
                    self.screen.blit(text, font_rect)
                    text = self.font.render("in 2025", True, COLORS["dark"]["text"])
                    font_rect = text.get_frect(center=(WIDTH / 2, HEIGHT / 2 + 40))
                    self.screen.blit(text, font_rect)
                if pygame.time.get_ticks() - 25000 >= self.timer:
                    self.load_home_menu()
            if hasattr(self, "ball"):
                if self.ball.win:
                    if not self.end and self.level == 25:
                        self.load_credits()
                    else:
                        text = self.font.render("You Won!", True, COLORS[self.mode]["text"])
                        font_rect = text.get_frect(center=(WIDTH / 2, HEIGHT / 16))
                        if self.state == "game":
                            self.screen.blit(text, font_rect)
                        if not self.is_button:
                            self.is_button = True
                            if self.level == 25 and self.end:
                                Button((100, 40), (WIDTH / 2, font_rect.centery + 60), "Home", self.all_sprites, self.load_home_menu, self.mode)
                            else:
                                Button((100, 40), (WIDTH / 2, font_rect.centery + 60), "Next", self.all_sprites, self.next_level, self.mode)
            if self.state == "home":
                self.home.update()
                self.mode = self.home.mode
            elif self.state == "game":
                self.all_sprites.update(dt)
                self.all_sprites.draw(self.screen)
            elif self.state == "credits":
                self.credits.update()

            pygame.display.update()

        pygame.quit()
        self.store()
    
    def store(self):
        data = {"current level": self.level, "max level": self.max_level, "mode": self.mode, "end": self.end}
        with open(self.json_path, "w") as fp:
            json.dump(data, fp)

game = Game()
game.main_loop()
