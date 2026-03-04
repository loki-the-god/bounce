from buttons import *
from settings import *
from utils import resource_path

class Home:
    def __init__(self, play_func, mode):
        self.title_font = pygame.font.Font(None, 90)
        self.mode = mode
        self.font = pygame.font.Font(None, 50)
        self.screen = pygame.display.get_surface()
        self.buttons = pygame.sprite.Group()
        self.level_buttons = pygame.sprite.Group()
        self.settings_buttons = pygame.sprite.Group()
        self.credits = pygame.sprite.Group()
        self.level_load = play_func
        size = (120, 40)
        self.play_button = Button(size, (WIDTH / 2, HEIGHT / 2 - 50), "Play", self.buttons, self.level_load, self.mode)
        self.select_button = Button(size, (WIDTH / 2, HEIGHT / 2 + GAP_SIZE), "Select", self.buttons, self.select, self.mode)
        topleft_pos = [i/2 + 20 for i in size]
        topright_pos = tuple([WIDTH - topleft_pos[0], topleft_pos[1]])
        topleft_pos = tuple(topleft_pos)
        Button(size, topright_pos, "Settings", self.buttons, self.load_settings, self.mode)
        Button(size, topleft_pos, "Credits", self.buttons, self.load_credits, self.mode)
        self.state = "home"

    def load_settings(self):
        self.state = "settings"
        Sun((WIDTH / 2 - 70, 350), self.settings_buttons)
        Moon((WIDTH / 2 + 70, 350), self.settings_buttons)
        self.chooser = MenuChooser((WIDTH / 2, 350), self.settings_buttons, self.mode)
        size = (100, 40)
        pos = tuple([i/2 + 20 for i in size])
        Button(size, pos, "< Back", self.settings_buttons, self.back, self.mode)

    def load_credits(self):
        self.state = "credits"
        size = (100, 40)
        pos = tuple([i/2 + 20 for i in size])
        Button(size, pos, "< Back", self.credits, self.back, self.mode)

    def select(self):
        self.check_level()
        self.max_level = self.level_data["max level"]
        self.state = "select"
        gap = 100
        x_base = WIDTH / 2 - gap * 3.5
        y_base = HEIGHT / 2 + 100 - gap * 2
        for i in range(1, 26):
            color = COLORS[self.mode]["hover"] if i <= self.max_level else COLORS[self.mode]["bg2"]
            bg = COLORS[self.mode]["background"] if i <= self.max_level else COLORS[self.mode]["bg2"]
            div, mod = divmod(i - 1, 8)
            Button((50, 50), (x_base + mod * 100, y_base + div * 100), str(i), self.level_buttons, self.level, self.mode, args=i, bg_color=bg, hover_color=color)
        size = (100, 40)
        pos = tuple([i/2 + 20 for i in size])
        Button(size, pos, "< Back", self.level_buttons, self.back, self.mode)

    def back(self):
        self.state = "home"
        size = (120, 40)
        for sprite in self.buttons:
            sprite.kill()
        self.play_button = Button(size, (WIDTH / 2, HEIGHT / 2 - 50), "Play", self.buttons, self.level_load, self.mode)
        self.select_button = Button(size, (WIDTH / 2, HEIGHT / 2 + GAP_SIZE), "Select", self.buttons, self.select, self.mode)
        topleft_pos = [i/2 + 20 for i in size]
        topright_pos = tuple([WIDTH - topleft_pos[0], topleft_pos[1]])
        Button(size, topright_pos, "Settings", self.buttons, self.load_settings, self.mode)
        Button(size, topleft_pos, "Credits", self.buttons, self.load_credits, self.mode)

    def check_level(self):
        with open(resource_path(join("data", "finished.json")), "r") as fp:
            self.level_data = json.load(fp)

    def level(self, num):
        with open(resource_path(join("data", "finished.json")), "w") as fp:
            data = self.level_data
            if num < self.max_level:
                data["current level"] = num
            json.dump(data, fp)
        self.check_level()
        self.level_load()
        
    def update(self):
        if self.state == "home":
            self.title = self.title_font.render("Bounce!", True, COLORS[self.mode]["launcher"])
            self.title_rect = self.title.get_frect(center=(WIDTH / 2, 200))
            self.screen.blit(self.title, self.title_rect)
        elif self.state == "select":
            self.menu_title = self.title_font.render("SELECT LEVEL", True, COLORS[self.mode]["text"])
            self.menu_rect = self.menu_title.get_frect(center=(WIDTH / 2, 100))
            self.screen.blit(self.menu_title, self.menu_rect)
        elif self.state == "settings":
            self.menu_title = self.title_font.render("SETTINGS", True, COLORS[self.mode]["text"])
            self.menu_rect = self.menu_title.get_frect(center=(WIDTH / 2, 100))
            self.screen.blit(self.menu_title, self.menu_rect)
            self.text = self.font.render("Theme", True, COLORS[self.mode]["text"])
            self.text_rect = self.text.get_frect(center=(WIDTH / 2, 300))
            self.screen.blit(self.text, self.text_rect)
        elif self.state == "credits":
            self.menu_title = self.title_font.render("CREDITS", True, COLORS[self.mode]["text"])
            self.menu_rect = self.menu_title.get_frect(center=(WIDTH / 2, 100))
            self.screen.blit(self.menu_title, self.menu_rect)
            self.text = self.font.render("Made by Loïc Lejarraga", True, COLORS[self.mode]["text"])
            self.text_rect = self.text.get_frect(center=(WIDTH / 2, 300))
            self.screen.blit(self.text, self.text_rect)
            self.text = self.font.render("in 2025", True, COLORS[self.mode]["text"])
            self.text_rect = self.text.get_frect(center=(WIDTH / 2, 330))
            self.screen.blit(self.text, self.text_rect)
        match self.state:
            case "home":
                updated = self.buttons
            case "select":
                updated = self.level_buttons
            case "settings":
                updated = self.settings_buttons
            case "credits":
                updated = self.credits
        if hasattr(self, "chooser"):
            if self.mode != self.chooser.mode:
                for sprite in self.settings_buttons:
                    if isinstance(sprite, Button):
                        if sprite.text == "< Back":
                            sprite.kill()
                size = (100, 40)
                pos = tuple([i/2 + 20 for i in size])
                Button(size, pos, "< Back", self.settings_buttons, self.back, self.chooser.mode)
            self.mode = self.chooser.mode
        updated.update(None)
        updated.draw(self.screen)

class Sun(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.image.load(resource_path(join("assets", "Sun.png"))).convert_alpha()
        self.rect = self.image.get_frect(center=pos)

class Moon(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.image.load(resource_path(join("assets", "Moon.png"))).convert_alpha()
        self.rect = self.image.get_frect(center=pos)

class MenuChooser(pygame.sprite.Sprite):
    def __init__(self, pos, groups, mode):
        super().__init__(groups)
        self.mode = mode
        self.frames = import_folder("assets", "menu chooser")
        self.state = "right" if mode == "dark" else "left"
        self.image = self.frames[self.state]
        self.rect = self.image.get_frect(center=pos)

    def flip_state(self):
        self.state = "left" if self.state == "right" else "right"

    def click(self):
        self.hover = self.rect.collidepoint(pygame.mouse.get_pos())
        if self.hover:
            if pygame.mouse.get_just_released()[0]:
                self.flip_state()
        self.image = self.frames[self.state]
        if self.state == "left":
            self.mode = "light"
        else:
            self.mode = "dark"

    def update(self, _):
        self.click()

def import_folder(*path):
    surfs = {}
    folder = resource_path(join(*path))
    for folder_path, _, names in walk(folder):
        for name in names:
            full_path = join(folder_path, name)
            surfs[name.split(".")[0]] = pygame.image.load(resource_path(full_path)).convert_alpha()
    return surfs