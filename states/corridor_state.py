import pygame
from core.game_state import State
from core.settings import *
from core.resources import ResourceManager
from ui.button import Button
from core.utils import rel_y, rel_x
from core.save_load import save

class CorridorState(State):
    def __init__(self, player, state_manager):
        super().__init__()
        self.player = player
        self.state_manager = state_manager
        self.bg = ResourceManager.get_image("corridor_bg")
        self.font = ResourceManager.get_font("large")
        self.small_font = ResourceManager.get_font("small")
        self.button_cabinet = Button(
            pygame.Rect(rel_x(300), rel_y(120), rel_x(150), rel_y(60)),
            "",
            self.go_to_cabinet,
            alpha=99,
            hover_color=LIGHT_GRAY,
        )
        self.button_tutor = Button(
            pygame.Rect(rel_x(640), rel_y(300), rel_x(200), rel_y(60)),
            "",
            self.go_to_tutor,
            alpha=99,
            hover_color=LIGHT_GRAY,
        )
        self.menu_button = Button(
            pygame.Rect(SCREEN_WIDTH - 70, 10, 60, 30),
            "Меню", self.go_to_menu,
            font=self.small_font,
            normal_color=(100, 100, 200), hover_color=(130, 130, 230), pressed_color=(70, 70, 150),
            text_color=WHITE
        )

    def go_to_cabinet(self):
        self.state_manager.change_state("cabinet")

    def go_to_tutor(self):
        self.state_manager.change_state("tutor")
    
    def go_to_menu(self):
        save(self.player.to_dict(), SAVE_PATH)
        self.state_manager.change_state("menu")

    def handle_events(self, events):
        for event in events:
            self.button_cabinet.handle_event(event)
            self.button_tutor.handle_event(event)
            self.menu_button.handle_event(event)

    def update(self, dt):
        self.player.update_energy(dt)
        self.button_cabinet.update(dt)
        self.button_tutor.update(dt)
        self.menu_button.update(dt)

    def draw(self, screen):
        screen.blit(self.bg, (0, 0))
        title = self.font.render("Коридор", True, BLACK)
        title_rect = title.get_rect(center=(rel_x(540), rel_y(50)))
        screen.blit(title, title_rect)
        self.button_cabinet.draw(screen)
        self.button_tutor.draw(screen)
        self.menu_button.draw(screen)
        info_font = ResourceManager.get_font("small")
        info_text = f"Жетоны: {self.player.total_tokens}\n  Энергия: {int(self.player.energy)}"
        info_surf = info_font.render(info_text, True, WHITE)
        screen.blit(info_surf, (20, SCREEN_HEIGHT - 40))