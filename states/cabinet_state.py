import pygame
import random
import sys
from core.utils import rel_y, rel_x
from core.game_state import State
from core.settings import *
from core.resources import ResourceManager
from core.save_load import save
from ui.button import Button
from ui.progress_bar import ProgressBar
from entities.player import Player
from entities.progression import Progression
from ui.dialog_box import DialogBox
from core.settings import Debug


class CabinetState(State):
    def __init__(self, player, state_manager):
        super().__init__()
        self.player = player
        self.state_manager = state_manager
        self.bg = ResourceManager.get_image("cabinet_bg")
        self.token_icon = ResourceManager.get_image("token_icon")
        self.energy_icon = ResourceManager.get_image("energy_icon")
        self.font = ResourceManager.get_font("default")
        self.small_font = ResourceManager.get_font("small")
        self.teacher_img = ResourceManager.get_image("teacher")
        self._tmp_click_flag = False
        self.click_area = pygame.Rect(SCREEN_WIDTH/7.714, SCREEN_HEIGHT/1.565, 
                                      SCREEN_WIDTH/1.35, SCREEN_HEIGHT/2.88)
        self.teacher_click_rect = pygame.Rect(SCREEN_WIDTH/6, SCREEN_HEIGHT/9, 
                                              SCREEN_WIDTH/9, SCREEN_HEIGHT/3.27)
        self.teacher_hovered = False
        bar_rect = pygame.Rect(SCREEN_WIDTH/2.918, SCREEN_HEIGHT/1.8, 
                               SCREEN_WIDTH/3.6, SCREEN_HEIGHT/36)
        self.progress_bar = ProgressBar(bar_rect, 1)
        btn_rect = pygame.Rect(SCREEN_WIDTH/1.227, SCREEN_HEIGHT/7.2,
                               SCREEN_WIDTH/9, SCREEN_HEIGHT/3.2)
        self.button_corridor = Button(
            btn_rect, "Коридор", self.go_to_corridor,
            alpha=90,
            normal_color=LIGHT_GRAY, hover_color=WHITE, pressed_color=BLUE,
            text_color=BLACK, font=pygame.font.Font(None, 36))
        self.quit_button = Button(
            pygame.Rect(rel_x(1010), rel_y(10), rel_x(60), rel_y(30)),
            "Выход", self.quit_game,
            font=self.small_font,
            normal_color=RED, hover_color=(255,80,80), pressed_color=(150,0,0),
            text_color=WHITE)
        self.menu_button = Button(
            pygame.Rect(rel_x(900), rel_y(10), rel_x(60), rel_y(30)),
            "Меню", self.go_to_menu,
            font=self.small_font,
            normal_color=(100, 100, 200), hover_color=(130, 130, 230), pressed_color=(70, 70, 150),
            text_color=WHITE)
        self.click_sound = ResourceManager.get_sound("click")
        self.token_sound = ResourceManager.get_sound("token")
        self.fanfare_sound = ResourceManager.get_sound("fanfare")
        self.clicks_since_autosave = 0
        self.dialog_box = DialogBox(pygame.Rect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT))
        self.click_channel = None
        self.last_click_time = 0.0
        self.inactivity_timeout = 2.5
        self.sound_playing = False
        self.vol_down_btn = Button(
            pygame.Rect(rel_x(850), rel_y(10), rel_x(30), rel_y(30)),
            "-", self.decrease_volume,
            font=self.small_font,
            normal_color=(80,80,80), hover_color=(120,120,120), pressed_color=(50,50,50),
            text_color=WHITE)
        self.vol_up_btn = Button(
            pygame.Rect(rel_x(890), rel_y(10), rel_x(30), rel_y(30)),
            "+", self.increase_volume,
            font=self.small_font,
            normal_color=(80,80,80), hover_color=(120,120,120), pressed_color=(50,50,50),
            text_color=WHITE)

    def _stop_click_sound(self):
        """Принудительно остановить звук и сбросить флаги."""
        if self.click_channel and self.click_channel.get_busy():
            self.click_channel.stop()
        self.sound_playing = False
        self.click_channel = None
        self.last_click_time = 0.0
    def decrease_volume(self):
        from core.settings import current_sound_volume
        new_vol = max(0.0, current_sound_volume - 0.1)
        self._set_sound_volume(new_vol)

    def increase_volume(self):
        from core.settings import current_sound_volume
        new_vol = min(1.0, current_sound_volume + 0.1)
        self._set_sound_volume(new_vol)

    def _set_sound_volume(self, volume):
        import core.settings
        core.settings.current_sound_volume = round(volume, 1)
        ResourceManager.set_sound_volume(core.settings.current_sound_volume)

    def quit_game(self):
        self._stop_click_sound()
        save(self.player.to_dict(), SAVE_PATH)
        pygame.quit()
        sys.exit()

    def go_to_menu(self):
        self._stop_click_sound()
        try:
            save(self.player.to_dict(), SAVE_PATH)
            self.state_manager.change_state("menu")
        except Exception as e:
            print(f"Ошибка в go_to_menu: {e}")
            import traceback
            traceback.print_exc()

    def go_to_corridor(self):
        self._stop_click_sound()
        self.state_manager.change_state("corridor")

    def _show_teacher_dialog(self):
        phrases = ResourceManager.get_dialog("teacher", "idle")
        if phrases:
            text = random.choice(phrases)
        else:
            text = "Пишите, студент! Каждый клик приближает вас к диплому."
        teacher_width, teacher_height = 200, 300
        max_dialog_width = SCREEN_WIDTH - teacher_width - 80
        dialog_width = min(500, max_dialog_width)
        dialog_height = 180
        teacher_x = 30
        teacher_y = SCREEN_HEIGHT//2 - teacher_height//2
        dialog_x = teacher_x + teacher_width + 90
        dialog_y = SCREEN_HEIGHT//2 - dialog_height//2
        if dialog_x + dialog_width > SCREEN_WIDTH:
            dialog_x = SCREEN_WIDTH - dialog_width - 10
            teacher_x = dialog_x - teacher_width - 20
            if teacher_x < 10:
                teacher_x = 10
        dialog_y = max(10, dialog_y)
        if dialog_y + dialog_height > SCREEN_HEIGHT - 10:
            dialog_y = SCREEN_HEIGHT - dialog_height - 10
        if not hasattr(self, 'dialog_original_rect'):
            self.dialog_original_rect = self.dialog_box.rect.copy()
        self.dialog_box.rect.topleft = (dialog_x, dialog_y)
        self.dialog_box.show_text(text, speaker="Преподаватель")
        self.dialog_teacher_rect = pygame.Rect(teacher_x, teacher_y, teacher_width, teacher_height)

    def handle_events(self, events):
        for ev in events:
            if self.dialog_box.active:
                self.dialog_box.handle_event(ev)
                continue
            self.vol_down_btn.handle_event(ev)
            self.vol_up_btn.handle_event(ev)
            self.quit_button.handle_event(ev)
            self.menu_button.handle_event(ev)
            self.button_corridor.handle_event(ev)
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.teacher_click_rect.collidepoint(ev.pos):
                    self._show_teacher_dialog()
                elif self.click_area.collidepoint(ev.pos):
                    self._handle_click()
            elif ev.type == pygame.MOUSEMOTION:
                self.teacher_hovered = self.teacher_click_rect.collidepoint(ev.pos)
                if self.teacher_hovered or self.click_area.collidepoint(ev.pos):
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
                else:
                    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

    def _handle_click(self):
        # --- Основная логика (жетоны, прогресс) ---
        token_earned = self.player.perform_click()
        if token_earned:
            if self.token_sound:
                self.token_sound.play()
            if self.player.is_game_finished():
                if self.fanfare_sound:
                    self.fanfare_sound.play()
                self.state_manager.change_state("ending")
                return

        self._update_progress_bar()
        self.clicks_since_autosave += 1
        if self.clicks_since_autosave >= AUTOSAVE_CLICKS_INTERVAL:
            save(self.player.to_dict(), SAVE_PATH)
            self.clicks_since_autosave = 0

        # --- Управление длинным звуком (без наложения) ---
        if self.click_sound is not None:
            self.last_click_time = pygame.time.get_ticks() / 1000.0
            if not self.sound_playing:
                # Запускаем звук и запоминаем канал
                self.click_channel = self.click_sound.play()
                if self.click_channel is not None:
                    self.sound_playing = True

    def _draw_click_area(self, screen):
        rect = self.click_area
        overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        overlay.fill((50,50,50,50))
        screen.blit(overlay, rect.topleft)
        clr = RED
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

    def _draw_teacher_area(self, screen):
        rect = self.teacher_click_rect
        if self.teacher_hovered:
            col = (80,80,80,100)
        else:
            col = (30,30,30,100)
        overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        overlay.fill(col)
        screen.blit(overlay, rect.topleft)
        grn = GREEN
        L = 20
        thick = 4
        pygame.draw.line(screen, grn, rect.topleft, (rect.left+L, rect.top), thick)
        pygame.draw.line(screen, grn, rect.topleft, (rect.left, rect.top+L), thick)
        pygame.draw.line(screen, grn, rect.topright, (rect.right-L, rect.top), thick)
        pygame.draw.line(screen, grn, rect.topright, (rect.right, rect.top+L), thick)
        pygame.draw.line(screen, grn, rect.bottomleft, (rect.left+L, rect.bottom), thick)
        pygame.draw.line(screen, grn, rect.bottomleft, (rect.left, rect.bottom-L), thick)
        pygame.draw.line(screen, grn, rect.bottomright, (rect.right-L, rect.bottom), thick)
        pygame.draw.line(screen, grn, rect.bottomright, (rect.right, rect.bottom-L), thick)

    def _update_progress_bar(self):
        total_needed = Progression.calc_clicks_for_token(self.player.k, self.player.n)
        done = total_needed - self.player.clicks_until_token
        self.progress_bar.set_values(done, total_needed)

    def update(self, dt):
        if self.dialog_box.active:
            self.dialog_box.update(dt)
        else:
            if hasattr(self, 'dialog_original_rect'):
                self.dialog_box.rect = self.dialog_original_rect.copy()
                if hasattr(self, 'dialog_original_width'):
                    self.dialog_box.width = self.dialog_original_width
                    self.dialog_box.rect.width = self.dialog_original_width
                    del self.dialog_original_width
                del self.dialog_original_rect
            self.quit_button.update(dt)
            self.menu_button.update(dt)
            self.player.update_energy(dt)
            self.button_corridor.update(dt)
            self.vol_down_btn.update(dt)
            self.vol_up_btn.update(dt)
            if self.sound_playing and self.click_channel:
                now = pygame.time.get_ticks() / 1000.0
                if now - self.last_click_time > self.inactivity_timeout:
                    self.click_channel.stop()
                    self.sound_playing = False
                    self.click_channel = None
                elif not self.click_channel.get_busy():
                    self.sound_playing = False
                    self.click_channel = None

    def draw(self, screen):
        screen.blit(self.bg, (0,0))
        if not self.dialog_box.active:
            self.button_corridor.draw(screen)
        if not self.dialog_box.active and Debug.show_ar:
            self._draw_click_area(screen)
            self._draw_teacher_area(screen)
        self._draw_resource_panel(screen)
        self.progress_bar.draw(screen)
        self.dialog_box.draw(screen)
        if self.dialog_box.active and hasattr(self, 'dialog_teacher_rect') and self.teacher_img is not None:
            scaled = pygame.transform.scale(self.teacher_img, self.dialog_teacher_rect.size)
            screen.blit(scaled, self.dialog_teacher_rect.topleft)
        self.quit_button.draw(screen)
        self.menu_button.draw(screen)

    def _get_battery_image(self):
        percent = self.player.energy / MAX_ENERGY
        imgs = ResourceManager.get_image("battery")
        if not imgs:
            return self.energy_icon
        if percent <= 0.33:
            return imgs[0]
        elif percent <= 0.66:
            return imgs[1]
        else:
            return imgs[2]

    def _draw_resource_panel(self, screen):
        pygame.draw.rect(screen, DARK_BLUE, (0,0,SCREEN_WIDTH,50))
        pygame.draw.line(screen, WHITE, (0,50), (SCREEN_WIDTH,50), 2)
        screen.blit(self.token_icon, (10,9))
        token_txt = self.font.render(f"{self.player.total_tokens}", True, WHITE)
        screen.blit(token_txt, (50,15))
        bat = self._get_battery_image()
        screen.blit(bat, (200,9))
        en_txt = self.font.render(f"{int(self.player.energy)}/{MAX_ENERGY}", True, WHITE)
        screen.blit(en_txt, (240,15))
        screen.blit(self.font.render("Математика", True, WHITE), (400,15))
        course_txt = self.small_font.render(f"Курс: {self.player.course}  k={self.player.k}", True, WHITE)
        screen.blit(course_txt, (SCREEN_WIDTH - 400,15))

    def on_exit(self):
        """При выходе из состояния обязательно останавливаем звук."""
        self._stop_click_sound()
        super().on_exit()