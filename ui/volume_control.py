import pygame
from core.settings import current_sound_volume, current_music_volume
from core.resources import ResourceManager

class VolumeControl:
    def __init__(self, x, y, font):
        self.x = x
        self.y = y
        self.font = font
        self.button_size = 30
        self.spacing = 10
        self.buttons = []
        self._create_buttons()

    def _create_buttons(self):
        self.btn_sound_minus = pygame.Rect(self.x, self.y, self.button_size, self.button_size)
        self.btn_sound_plus = pygame.Rect(self.x + self.button_size + self.spacing, self.y, self.button_size, self.button_size)
        self.btn_music_minus = pygame.Rect(self.x, self.y + self.button_size + 5, self.button_size, self.button_size)
        self.btn_music_plus = pygame.Rect(self.x + self.button_size + self.spacing, self.y + self.button_size + 5, self.button_size, self.button_size)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            from core.settings import current_sound_volume, current_music_volume
            if self.btn_sound_minus.collidepoint(event.pos):
                new_vol = max(0.0, current_sound_volume - 0.1)
                self._set_sound_volume(new_vol)
            elif self.btn_sound_plus.collidepoint(event.pos):
                new_vol = min(1.0, current_sound_volume + 0.1)
                self._set_sound_volume(new_vol)
            elif self.btn_music_minus.collidepoint(event.pos):
                new_vol = max(0.0, current_music_volume - 0.1)
                self._set_music_volume(new_vol)
            elif self.btn_music_plus.collidepoint(event.pos):
                new_vol = min(1.0, current_music_volume + 0.1)
                self._set_music_volume(new_vol)

    def _set_sound_volume(self, volume):
        from core.settings import current_sound_volume
        current_sound_volume = round(volume, 1)
        ResourceManager.set_sound_volume(current_sound_volume)
        import core.settings
        core.settings.current_sound_volume = current_sound_volume

    def _set_music_volume(self, volume):
        import core.settings
        core.settings.current_music_volume = round(volume, 1)
        ResourceManager.set_music_volume(core.settings.current_music_volume)

    def draw(self, screen):
        from core.settings import current_sound_volume, current_music_volume
        pygame.draw.rect(screen, (100,100,100), self.btn_sound_minus)
        pygame.draw.rect(screen, (100,100,100), self.btn_sound_plus)
        pygame.draw.rect(screen, (100,100,100), self.btn_music_minus)
        pygame.draw.rect(screen, (100,100,100), self.btn_music_plus)
        minus_txt = self.font.render("-", True, (255,255,255))
        plus_txt = self.font.render("+", True, (255,255,255))
        screen.blit(minus_txt, (self.btn_sound_minus.x+10, self.btn_sound_minus.y+5))
        screen.blit(plus_txt, (self.btn_sound_plus.x+10, self.btn_sound_plus.y+5))
        screen.blit(minus_txt, (self.btn_music_minus.x+10, self.btn_music_minus.y+5))
        screen.blit(plus_txt, (self.btn_music_plus.x+10, self.btn_music_plus.y+5))
        sound_txt = self.font.render(f"Sound: {int(current_sound_volume*100)}%", True, (255,255,255))
        music_txt = self.font.render(f"Music: {int(current_music_volume*100)}%", True, (255,255,255))
        screen.blit(sound_txt, (self.btn_sound_plus.x + self.button_size + 10, self.y))
        screen.blit(music_txt, (self.btn_music_plus.x + self.button_size + 10, self.y + self.button_size + 5))