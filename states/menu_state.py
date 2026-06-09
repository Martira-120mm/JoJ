import pygame
import sys
from core.game_state import State
from core.settings import *
from core.resources import ResourceManager
from ui.button import Button
from core.save_load import load, save
from entities.player import Player

class MenuState(State):
    def __init__(self, state_manager):
        super().__init__()
        self.state_manager = state_manager
        self.bg = ResourceManager.get_image("cabinet_bg")
        if self.bg is None:
            self.bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.bg.fill((30, 30, 50))
        self.font_large = ResourceManager.get_font("large")
        self.font = ResourceManager.get_font("default")
        self.title = "ДИПЛОМНЫЙ КЛИК"
        self.subtitle = "Кликни свой диплом!"
        btn_width = 250
        btn_height = 60
        btn_x = (SCREEN_WIDTH - btn_width) // 2
        self.btn_new_game = Button(
            pygame.Rect(btn_x, SCREEN_HEIGHT // 2 - 80, btn_width, btn_height),
            "Новая игра", self.new_game,
            font=self.font_large,
            normal_color=(70, 130, 200), hover_color=(100, 160, 230), pressed_color=(50, 100, 160),
            text_color=WHITE
        )
        self.btn_continue = Button(
            pygame.Rect(btn_x, SCREEN_HEIGHT // 2, btn_width, btn_height),
            "Продолжить", self.continue_game,
            font=self.font_large,
            normal_color=(70, 130, 200), hover_color=(100, 160, 230), pressed_color=(50, 100, 160),
            text_color=WHITE
        )
        self.btn_exit = Button(
            pygame.Rect(btn_x, SCREEN_HEIGHT // 2 + 80, btn_width, btn_height),
            "Выход", self.quit_game,
            font=self.font_large,
            normal_color=(180, 60, 60), hover_color=(220, 80, 80), pressed_color=(140, 40, 40),
            text_color=WHITE
        )
        self.has_save = load(SAVE_PATH) is not None
        self.player = None

    def new_game(self):
        self.player = Player(None)
        self._start_game()

    def continue_game(self):
        save_data = load(SAVE_PATH)
        if save_data:
            self.player = Player(save_data)
            self._start_game()

    def _start_game(self):
        self.state_manager.states["cabinet"].player = self.player
        self.state_manager.states["corridor"].player = self.player
        self.state_manager.states["tutor"].player = self.player
        self.state_manager.states["ending"].player = self.player
        if hasattr(self.state_manager.states["tutor"], 'shop_menu'):
            self.state_manager.states["tutor"].shop_menu.player = self.player
        if self.player.is_game_finished():
            self.state_manager.change_state("ending")
        else:
            self.state_manager.change_state("cabinet")

    def quit_game(self):
        pygame.quit()
        sys.exit()

    def handle_events(self, events):
        for event in events:
            self.btn_new_game.handle_event(event)
            self.btn_continue.handle_event(event)
            self.btn_exit.handle_event(event)
    
    def update(self, dt):
        self.btn_new_game.update(dt)
        self.btn_continue.update(dt)
        self.btn_exit.update(dt)

    def draw(self, screen):
        screen.blit(self.bg, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        title_surf = self.font_large.render(self.title, True, YELLOW)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 - 50))
        screen.blit(title_surf, title_rect)
        subtitle_surf = self.font.render(self.subtitle, True, WHITE)
        subtitle_rect = subtitle_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        screen.blit(subtitle_surf, subtitle_rect)
        self.btn_new_game.draw(screen)
        if self.has_save:
            self.btn_continue.draw(screen)
        else:
            disabled_surf = pygame.Surface((250, 60), pygame.SRCALPHA)
            disabled_surf.fill((50, 50, 50, 150))
            screen.blit(disabled_surf, ((SCREEN_WIDTH - 250) // 2, SCREEN_HEIGHT // 2))
            text_surf = self.font_large.render("Продолжить", True, (100, 100, 100))
            text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
            screen.blit(text_surf, text_rect)
        self.btn_exit.draw(screen)