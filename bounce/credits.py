from settings import *
import random
import math

colors = [(255, 0, 0), (0, 255, 0), (0,0,255), (0, 255, 255), (255, 165, 0), (255, 255, 255), (230, 230, 250), (255, 192, 203)]

class Credits:
    def __init__(self):
        y = HEIGHT - 10
        self.launchers = [Launcher(WIDTH / 8, y, 3000), Launcher(3*WIDTH / 8, y, 2000), Launcher(5*WIDTH / 8, y, 4000), Launcher(7*WIDTH / 8, y, 5000)]
        self.screen = pygame.display.get_surface()

    def update(self):
        for launcher in self.launchers:
            launcher.loop(WIDTH, HEIGHT)
            launcher.draw()



class Projectile:
    WIDTH = 5
    HEIGHT = 10
    ALPHA_DEC = 3

    def __init__(self, x, y, xv, yv, color):
        self.x, self.y, self.xv, self.yv, self.color = x, y, xv, yv, color
        self.alpha = 255
        self.win = pygame.display.get_surface()

    def move(self):
        self.x += self.xv
        self.y += self.yv
        self.alpha = max(0, self.alpha - self.ALPHA_DEC)

    def draw(self):
        self.alpha_draw(self.win, self.color + (self.alpha,), (self.x, self.y, self.WIDTH, self.HEIGHT))

    @staticmethod
    def alpha_draw(surf, color, rect):
        shape = pygame.surface.Surface(pygame.rect.FRect(rect).size, pygame.SRCALPHA)
        pygame.draw.rect(shape, color, shape.get_frect())
        surf.blit(shape, rect)

class Firework:
    RADIUS = 10
    MAX, MIN = 50, 25
    VEL = 4

    def __init__(self, x, y, vel, height, color):
        self.x, self.y, self.vel, self.height, self.color = x, y, vel, height, color
        self.projectiles = []
        self.exploded = False
        self.win = pygame.display.get_surface()

    def draw(self):
        if not self.exploded:
            pygame.draw.circle(self.win, self.color, (self.x, self.y), self.RADIUS)

        for proj in self.projectiles:
            proj.draw()

    def explode(self):
        self.exploded = True
        num = random.randrange(self.MIN, self.MAX)
        if random.randint(0, 1) == 0:
            self.circle(num)
        else:
            self.star()

    def circle(self, num):
        angle_dif = math.pi*2 / num
        current_angle = 0
        vel = random.randrange(self.VEL - 1, self.VEL + 1)
        for _ in range(num):
            xv = math.sin(current_angle) * vel
            yv = math.cos(current_angle) * vel
            color = random.choice(colors)
            self.projectiles.append(Projectile(self.x, self.y, xv, yv, color))
            current_angle += angle_dif

    def star(self):
        angle_dif = math.pi/4
        current = 0
        for i in range(1, 65):
            vel = self.VEL + (i % 8)
            xv = math.sin(current) * vel
            yv = math.cos(current) * vel
            color = random.choice(colors)
            self.projectiles.append(Projectile(self.x, self.y, xv, yv, color))
            if i % 8 == 0:
                current += angle_dif

    def move(self, maxw, maxh):
        if not self.exploded:
            self.y += self.vel
            if self.y <= self.height:
                self.explode()

        remove = []
        for proj in self.projectiles:
            proj.move()

            if proj.x >= maxw or proj.x < 0:
                remove.append(proj)
            elif proj.y >= maxh or proj.y < 0:
                remove.append(proj)

        for proj in remove:
            self.projectiles.remove(proj)

class Launcher:
    WIDTH = 20
    HEIGHT = 20
    COLOR = "gray"

    def __init__(self, x, y, frequency):
        self.x, self.y, self.frequency = x, y, frequency
        self.timer = pygame.time.get_ticks()
        self.fireworks = []
        self.win = pygame.display.get_surface()

    def draw(self):
        pygame.draw.rect(self.win, self.COLOR, (self.x, self.y, self.WIDTH, self.HEIGHT))
        for firework in self.fireworks:
            firework.draw()

    def loop(self, max_w, max_h):
        current_time = pygame.time.get_ticks()
        elapse = current_time - self.timer
        if elapse >= self.frequency:
            self.timer = pygame.time.get_ticks()
            self.launch()

        remove = []
        for fire in self.fireworks:
            fire.move(max_w, max_h)
            if fire.exploded and len(fire.projectiles) == 0:
                remove.append(fire)

        for fire in remove:
            self.fireworks.remove(fire)

    def launch(self):
        color = random.choice(colors)
        height = random.randrange(50, 400)
        firework = Firework(self.x + self.WIDTH / 2, self.y, -5, height, color)
        self.fireworks.append(firework)