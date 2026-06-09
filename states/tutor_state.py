import pygame
from core.game_state import State
from core.settings import *
from core.resources import ResourceManager
from ui.button import Button
from ui.shop_menu import ShopMenu
from core.utils import rel_y, rel_x
from core.settings import Debug
from core.save_load import save


class TutorState(State):
    def __init__(self, player, state_manager):
        super().__init__()
        self.player = player
        self.state_manager = state_manager
        self.bg = ResourceManager.get_image("tutor_bg")
        self.font = ResourceManager.get_font("default")
        self.small_font = ResourceManager.get_font("small")
        self.tutor_click_rect = pygame.Rect(
            SCREEN_WIDTH/2 - SCREEN_WIDTH*0.19,
            SCREEN_HEIGHT/2 - SCREEN_HEIGHT*0.4,
            SCREEN_WIDTH/2.7,
            SCREEN_HEIGHT/1.8
        )
        self.tutor_hovered = False
        self.tutor_img = ResourceManager.get_image("tutor")
        self.button_back = Button(
            pygame.Rect(rel_x(0), rel_y(320), rel_x(130), rel_y(400)),
            "Коридор",
            self.go_back,
            font=self.small_font,
            alpha=80,
            normal_color=GRAY, hover_color=LIGHT_GRAY, pressed_color=BLUE,
            text_color=BLACK
            )
        self.menu_button = Button(
            pygame.Rect(SCREEN_WIDTH - 70, 10, 60, 30),
            "Меню", self.go_to_menu,
            font=self.small_font,
            normal_color=(100, 100, 200), hover_color=(130, 130, 230), pressed_color=(70, 70, 150),
            text_color=WHITE
            )
        self.shop_menu = ShopMenu(pygame.Rect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT), self.player, self.font, self.small_font)
        self._debug_click_count = 0

    def go_back(self):
        self.state_manager.change_state("corridor")
    
    def go_to_menu(self):
        save(self.player.to_dict(), SAVE_PATH)
        self.state_manager.change_state("menu")

    def handle_events(self, events):
        if self.shop_menu.active:
            for ev in events:
                self.shop_menu.handle_event(ev)
            return
        for event in events:
            self.button_back.handle_event(event)
            self.menu_button.handle_event(event)
        for ev in events:
            self.button_back.handle_event(ev)
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.tutor_click_rect.collidepoint(ev.pos):
                    self.shop_menu.open()
                    self._debug_click_count += 1
            elif ev.type == pygame.MOUSEMOTION:
                self.tutor_hovered = self.tutor_click_rect.collidepoint(ev.pos)
                if self.tutor_hovered:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                else:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

    def update(self, dt):
        if self.shop_menu.active:
            self.shop_menu.update(dt)
        else:
            self.player.update_energy(dt)
            self.button_back.update(dt)
            self.menu_button.update(dt)

    def draw(self, screen):
        screen.blit(self.bg, (0,0))
        if not self.shop_menu.active and Debug.show_ar:
            self._draw_tutor_area(screen)
        res_text = f"Жетоны: {self.player.total_tokens}   Энергия: {int(self.player.energy)}   Курс: {self.player.course}   k={self.player.k}"
        res_surf = self.small_font.render(res_text, True, WHITE)
        screen.blit(res_surf, (SCREEN_WIDTH//2 - res_surf.get_width()//2, SCREEN_HEIGHT - rel_y(50)))
        if not self.shop_menu.active:
            self.button_back.draw(screen)
            self.menu_button.draw(screen)
        self.shop_menu.draw(screen)

    def _draw_tutor_area(self, screen):
        rect = self.tutor_click_rect
        fill = (80,80,80,100) if self.tutor_hovered else (30,30,30,100)
        overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        overlay.fill(fill)
        screen.blit(overlay, rect.topleft)
        clr = GREEN
        L = 20
        thick = 4
        pygame.draw.line(screen, clr, rect.topleft, (rect.left+L, rect.top), thick)
        pygame.draw.line(screen, clr, rect.topleft, (rect.left, rect.top+L), thick)
        pygame.draw.line(screen, clr, rect.topright, (rect.right-L, rect.top), thick)
        pygame.draw.line(screen, clr, rect.topright, (rect.right, rect.top+L), thick)
        pygame.draw.line(screen, clr, rect.bottomleft, (rect.left+L, rect.bottom), thick)
        pygame.draw.line(screen, clr, rect.bottomleft, (rect.left, rect.bottom-L), thick)
        pygame.draw.line(screen, clr, rect.bottomright, (rect.right-L, rect.bottom), thick)
        pygame.draw.line(screen, clr, rect.bottomright, (rect.right, rect.bottom-L), thick)
