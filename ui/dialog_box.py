import pygame
from core.settings import *
from ui.button import Button

class DialogBox:
    def __init__(self, screen_rect, font=None, small_font=None):
        self.screen_rect = screen_rect
        self.font = font or pygame.font.Font(None, 32)
        self.small_font = small_font or pygame.font.Font(None, 24)
        self.width = screen_rect.width - 350
        self.height = 180
        self.rect = pygame.Rect(
            (screen_rect.width - self.width) // 2,
            screen_rect.height - self.height - 20,
            self.width,
            self.height
        )
        self.active = False
        self.text = ""
        self.speaker = ""
        self.full_text = ""
        self.char_index = 0
        self.text_speed = 30
        self.time_accum = 0.0
        self.finished = False
        self.buttons = []
        self.choice_mode = False
        self.choice_result = None
        self.bg_color = (20,20,40,220)
        self.border_color = WHITE
        self.text_color = WHITE
        self.name_color = YELLOW

    def show_text(self, text, speaker="Преподаватель"):
        self.active = True
        self.choice_mode = False
        self.speaker = speaker
        self.full_text = text
        self.text = ""
        self.char_index = 0
        self.finished = False
        self.time_accum = 0.0
        self.buttons.clear()

    def show_choice(self, text, speaker, choices, callback):
        self.active = True
        self.choice_mode = True
        self.speaker = speaker
        self.full_text = text
        self.text = text
        self.char_index = len(text)
        self.finished = True
        self.time_accum = 0.0
        self.buttons.clear()
        self.choice_callback = callback
        btn_w, btn_h = 150, 40
        spacing = 30
        total_w = len(choices) * btn_w + (len(choices)-1) * spacing
        start_x = self.rect.x + (self.width - total_w) // 2
        y = self.rect.y + self.height - 60
        for i, label in enumerate(choices):
            btn_rect = pygame.Rect(start_x + i*(btn_w+spacing), y, btn_w, btn_h)
            btn = Button(btn_rect, label, lambda idx=i: self._on_choice(idx),
                         font=self.small_font,
                         normal_color=GRAY, hover_color=LIGHT_GRAY, pressed_color=BLUE,
                         text_color=BLACK)
            self.buttons.append(btn)

    def _on_choice(self, index):
        self.choice_result = index
        self.hide()
        if hasattr(self, 'choice_callback'):
            self.choice_callback(index)

    def hide(self):
        self.active = False
        self.buttons.clear()

    def handle_event(self, event):
        if not self.active:
            return False
        if self.choice_mode:
            for btn in self.buttons:
                btn.handle_event(event)
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.finished:
                self.hide()
            else:
                self.text = self.full_text
                self.char_index = len(self.full_text)
                self.finished = True
            return True
        return False

    def update(self, dt):
        if not self.active:
            return
        if not self.choice_mode and not self.finished:
            self.time_accum += dt
            chars = int(self.time_accum * self.text_speed)
            if chars > 0:
                self.time_accum = 0.0
                self.char_index = min(self.char_index + chars, len(self.full_text))
                self.text = self.full_text[:self.char_index]
                if self.char_index >= len(self.full_text):
                    self.finished = True

    def draw(self, screen):
        if not self.active:
            return
        overlay = pygame.Surface((self.screen_rect.width, self.screen_rect.height), pygame.SRCALPHA)
        overlay.fill((0,0,0,128))
        screen.blit(overlay, (0,0))
        surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        surf.fill(self.bg_color)
        pygame.draw.rect(surf, self.border_color, surf.get_rect(), 2)
        name_surf = self.small_font.render(self.speaker, True, self.name_color)
        surf.blit(name_surf, (15,10))
        if self.choice_mode:
            self._render_text(surf, self.full_text, (15,45))
        else:
            self._render_text(surf, self.text, (15,45))
        if not self.choice_mode and self.finished:
            ind = self.small_font.render("▼", True, WHITE)
            ind_rect = ind.get_rect(bottomright=(self.width-20, self.height-15))
            surf.blit(ind, ind_rect)
        screen.blit(surf, self.rect.topleft)
        for btn in self.buttons:
            btn.draw(screen)

    def _render_text(self, surface, text, pos):
        words = text.split(' ')
        x, y = pos
        max_w = self.width - 30
        space = self.font.size(' ')[0]
        for w in words:
            w_surf = self.font.render(w, True, self.text_color)
            w_w = w_surf.get_width()
            if x + w_w > max_w:
                x = pos[0]
                y += self.font.get_linesize()
            surface.blit(w_surf, (x,y))
            x += w_w + space