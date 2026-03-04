from settings import *

class Button(pygame.sprite.Sprite):
    def __init__(self, size, pos, text, groups, func, mode, border=10, border_radius=5, border_color=None, text_color=None, bg_color=None, txt_size=40, hover_color=None, args=None):
        super().__init__(groups)
        self.mode = mode
        self.screen = pygame.display.get_surface()
        self.size = size
        self.image = pygame.surface.Surface((size[0] + border * 2, size[1] + border * 2), pygame.SRCALPHA)
        self.bg = COLORS[self.mode]["background"] if bg_color is None else bg_color
        self.border_clr = COLORS[self.mode]["black"] if border_color is None else border_color
        self.border = border
        self.border_radius = border_radius
        pygame.draw.rect(self.image, self.border_clr, pygame.rect.FRect((0, 0), (size[0] + border * 2, size[1] + border * 2)), 0, border_radius)
        pygame.draw.rect(self.image, self.bg, pygame.rect.FRect((border, border), size), 0, border_radius)
        self.rect = self.image.get_frect(center=pos)
        self.font = pygame.font.Font(None, txt_size)
        self.hover_clr = COLORS[self.mode]["hover"] if hover_color is None else hover_color
        self.text = text
        self.text_color = COLORS[self.mode]["text"] if text_color is None else text_color
        self.func = func
        self.hover = False
        self.args = args

    def check_mouse(self):
        mouse_pos = pygame.mouse.get_pos()
        self.hover = self.rect.collidepoint(mouse_pos)

    def effects(self):
        pygame.draw.rect(self.image, self.border_clr, pygame.rect.FRect((0, 0), (self.size[0] + self.border * 2, self.size[1] + self.border * 2)), 0, self.border_radius)
        if self.hover:
            pygame.draw.rect(self.image, self.hover_clr, pygame.rect.FRect((self.border, self.border), self.size), 0, self.border_radius)
        else:
            pygame.draw.rect(self.image, self.bg, pygame.rect.FRect((self.border, self.border), self.size), 0, self.border_radius)

    def click(self):
        if self.hover:
            if pygame.mouse.get_just_released()[0]:
                try:
                    self.func()
                except TypeError:
                    self.func(self.args)
                finally:
                    self.kill()

    def update(self, _):
        self.image.fill((0, 0, 0, 0))
        self.check_mouse()
        self.effects()
        self.click()
        text = self.font.render(self.text, True, self.text_color)
        cntr = (self.image.get_width() / 2, self.image.get_height() / 2)
        text_rect = text.get_frect(center=cntr)
        self.image.blit(text, text_rect)
