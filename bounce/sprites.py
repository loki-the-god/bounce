from settings import *

class Tile(pygame.sprite.Sprite):
    def __init__(self, pos: tuple, groups, mode):
        super().__init__(groups)
        self.mode = mode
        self.image = pygame.surface.Surface((TILE_SIZE, TILE_SIZE), pygame.constants.SRCALPHA)
        pygame.draw.rect(self.image, COLORS[self.mode]["tile"], pygame.rect.FRect((0, 0), (TILE_SIZE, TILE_SIZE)), 0, 5)
        self.rect = self.image.get_frect(topleft=pos)

    def update(self, _):
        pass

class Gap(pygame.sprite.Sprite):
    def __init__(self, size, pos: tuple, groups, mode):
        super().__init__(groups)
        self.mode = mode
        self.image = pygame.surface.Surface(size, pygame.constants.SRCALPHA)
        pygame.draw.rect(self.image, COLORS[self.mode]["tile"], pygame.rect.FRect((0, 0), size))
        self.rect = self.image.get_frect(center=pos)

    def update(self, _):
        pass

class SmallGap(Gap):
    def __init__(self, pos, groups, mode):
        super().__init__(SMALL_GAP_SIZE, pos, groups, mode)

class Ball(pygame.sprite.Sprite):
    def __init__(self, pos: tuple, groups: pygame.sprite.Group, tiles, gaps, rocks, launchers, end, portals, mode):
        super().__init__(groups)
        self.image = pygame.surface.Surface(BALL_SIZE, pygame.constants.SRCALPHA)
        self.mode = mode
        pygame.draw.circle(self.image, COLORS[self.mode]["ball"], (BALL_SIZE[0]/ 2, BALL_SIZE[1] / 2), BALL_SIZE[0] / 2)
        self.rect = self.image.get_frect(center=pos)
        self.direction = pygame.math.Vector2(-1, 0)
        self.tile_x, self.tile_y = tiles
        self.gaps = gaps
        self.rocks = rocks
        self.launchers = launchers
        self.portals = portals
        self.in_launcher = False
        self.moved_portal = False
        self.state = "idle"
        self.timer = 0
        self.elapse = 400
        for index, x_pos in enumerate(self.tile_x):
            if self.rect.centerx == x_pos:
                x = index
        for index, y_pos in enumerate(self.tile_y):
            if self.rect.centery == y_pos:
                y = index
        self._grid_pos = [x, y]
        self.offsets = [(0, 1), (0, -1), (-1, 0), (1, 0)]
        self.end = end
        self.win = False

    def input(self) -> None:
        keys = pygame.key.get_just_pressed()
        self.direction.x = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        self.direction.y = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
        if self.direction.x:
            self.direction.y = 0

    def check_launchers(self):
        self.in_launcher = self.rect.center in self.launchers
        
    @property
    def grid_pos(self):
        return self._grid_pos

    @grid_pos.setter
    def grid_pos(self, value: list[int | float]):
        x = value[0]
        y = value[1]
        self._grid_pos[0] = min(len(self.tile_x) - 1, max(0, x))
        self._grid_pos[1] = min(len(self.tile_y) - 1, max(0, y))

    def go_to_grid_pos(self) -> None:
        self.rect.centerx = self.tile_x[self.grid_pos[0]]
        self.rect.centery = self.tile_y[self.grid_pos[1]]
                
    def calc_moves(self):
        moves = {}
        if self.state == "idle":
            for (dx, dy) in self.offsets:
                jumps = 0
                new_dx = 0
                new_dy = 0
                gap_x = self.rect.centerx + ((TILE_SIZE + GAP_SIZE) / 2) * dx * -1
                gap_y = self.rect.centery + ((TILE_SIZE + GAP_SIZE) / 2) * dy * -1
                rock_x = self.rect.centerx
                rock_y = self.rect.centery
                while True:
                    if self.win:
                        moves[(dx, dy)] = [0, 0]
                        break
                    new_dx += 1 * dx
                    new_dy += 1 * dy
                    gap_x += (TILE_SIZE + GAP_SIZE) * dx
                    gap_y += (TILE_SIZE + GAP_SIZE) * dy
                    rock_x += (TILE_SIZE + GAP_SIZE) * dx
                    rock_y += (TILE_SIZE + GAP_SIZE) * dy
                    if not min(self.tile_x) <= gap_x <= max(self.tile_x) or not min(self.tile_y) <= gap_y <= max(self.tile_y):
                        moves[(dx, dy)] = [0, 0]
                        break
                    if (rock_x, rock_y) in self.rocks and not self.in_launcher:
                        moves[(dx, dy)] = [0, 0]
                        break
                    if (gap_x, gap_y) in self.gaps:
                        if jumps == 0:
                            if (rock_x, rock_y) not in self.rocks:
                                moves[(dx, dy)] = [dx, dy]
                                break
                    else:
                        jumps += 1
                    if jumps == 2:
                        if (rock_x, rock_y) not in self.rocks:
                            moves[(dx, dy)] = [new_dx, new_dy]
                            break
        else:
            moves = {(0, 1): [0, 0], (0, -1): [0, 0], (1, 0): [0, 0], (-1, 0): [0, 0]}
    
        if self.direction:
            x, y = self.direction
            x = int(x)
            y = int(y)
            if moves[(x, y)] != [0, 0]:
                self.moved_portal = False
            pos_x = self.grid_pos[0] + moves[(x, y)][0]
            pos_y = self.grid_pos[1] + moves[(x, y)][1]
            self.grid_pos = [pos_x, pos_y]

    def check_portals(self):
        for p1, p2 in self.portals:
            if self.grid_pos in (p1, p2) and not self.moved_portal and self.state == "idle":
                self.state = "portal"
                self.timer = pygame.time.get_ticks()

    def check_timer(self):
        if pygame.time.get_ticks() - self.timer >= self.elapse:
            if self.state == "portal":
                self.state = "idle"
                for p1, p2 in self.portals:
                    if self.grid_pos in (p1, p2):
                        if self.grid_pos == p1:
                            self.grid_pos = p2
                            self.moved_portal = True
                            break
                        else:
                            self.grid_pos = p1
                            self.moved_portal = True
                            break

    def move(self):
        self.input()
        self.check_launchers()
        self.calc_moves()
        self.check_portals()
        self.check_timer()
        self.go_to_grid_pos()
        if self.grid_pos == self.end:
            self.win = True

    def update(self, _):
        self.move()

class Circle(pygame.sprite.Sprite):
    def __init__(self, pos, groups, color):
        super().__init__(groups)
        self.image = pygame.surface.Surface(ROCK_SIZE, pygame.constants.SRCALPHA)
        pygame.draw.circle(self.image, color, (ROCK_SIZE[0] / 2, ROCK_SIZE[1] / 2), ROCK_SIZE[0] / 2)
        self.rect = self.image.get_frect(center=pos)

class Rock(Circle):
    def __init__(self, pos, groups, mode) -> None:
        super().__init__(pos, groups, COLORS[mode]["rock"])

class Goal(Circle):
    def __init__(self, pos, groups, mode) -> None:
        super().__init__(pos, groups, COLORS[mode]["end"])

class Launcher(Circle):
    def __init__(self, pos, groups, mode):
        super().__init__(pos, groups, COLORS[mode]["launcher"])

class Portal(Circle):
    def __init__(self, pos, groups, index, mode):
        super().__init__(pos, groups, COLORS[mode]["portal"][index])


