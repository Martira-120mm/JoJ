import pygame
import random
from core.settings import *
from ui.button import Button
from core.resources import ResourceManager

class ShopMenu:
    def __init__(self, screen_rect, player, font=None, small_font=None):
        self.screen_rect = screen_rect
        self.player = player
        self.font = font or pygame.font.Font(None, 32)
        self.small_font = small_font or pygame.font.Font(None, 24)
        self.tutor_img = ResourceManager.get_image("tutor")
        if self.tutor_img:
            self.tutor_size = (230, 320)
            self.tutor_img = pygame.transform.scale(self.tutor_img, self.tutor_size)
        else:
            self.tutor_size = (0,0)
        self.width = 550
        self.height = 300
        self.rect = pygame.Rect(
            (screen_rect.width - self.width)//2 + self.tutor_size[0] - 150,
            (screen_rect.height - self.height)//2 - 50,
            self.width, self.height
        )
        self.dialog_height = 100
        self.dialog_rect = pygame.Rect(self.rect.x, self.rect.bottom+15, self.width, self.dialog_height)
        self.dialog_text = ""
        self.dialog_speaker = "Тьютор"
        self.active = False
        self.buttons = []
        self.upgrade_items = []
        self.bg_color = (30,30,60,230)
        self.border_color = WHITE
        self.text_color = WHITE
        self.highlight_color = YELLOW
        self.dialog_bg_color = (20,20,40,220)
        self.dialog_border_color = WHITE
        self.dialog_text_color = WHITE
        self.dialog_name_color = YELLOW
        self.phrases = ResourceManager.get_dialog("tutor","greeting")
        if not self.phrases or not isinstance(self.phrases, list):
            self.phrases = ["Добро пожаловать! Здесь можно улучшить множитель k."]
        self._counter = 0

    def open(self):
        self.active = True
        self._load_random_dialog()
        self._build_buttons()

    def _load_random_dialog(self):
        self.dialog_text = random.choice(self.phrases)

    def _next_dialog(self):
        other = [p for p in self.phrases if p != self.dialog_text]
        self.dialog_text = random.choice(other) if other else random.choice(self.phrases)

    def close(self):
        self.active = False
        self.buttons.clear()
        self.upgrade_items.clear()

    def _build_buttons(self):
        self.buttons.clear()
        self.upgrade_items.clear()
        close_btn = Button(
            pygame.Rect(self.rect.right-30, self.rect.top+10, 20,20),
            "X", self.close,
            font=self.small_font,
            normal_color=RED, hover_color=(255,100,100), pressed_color=(200,0,0),
            text_color=WHITE
        )
        self.buttons.append(close_btn)
        cost = self.player.upgrade_cost()
        level = self.player.k
        btn_w, btn_h = 120, 40
        btn_x = self.rect.right - btn_w - 30
        btn_y = self.rect.y + 110
        buy_btn = Button(
            pygame.Rect(btn_x, btn_y, btn_w, btn_h),
            "Купить",
            lambda: self._buy_upgrade("k"),
            font=self.small_font,
            normal_color=GREEN, hover_color=LIGHT_GRAY, pressed_color=BLUE,
            text_color=BLACK
        )
        self.buttons.append(buy_btn)
        self.upgrade_items.append({
            "name": "Множитель кликов (k)",
            "desc_lines": [f"Текущий уровень: {level}", f"Стоимость: {cost} жетонов"],
            "button": buy_btn,
            "type": "k"
        })
        
    def _buy_upgrade(self, typ):
        if typ == "k":
            if self.player.buy_upgrade():
                self._build_buttons()
                self._load_random_dialog()
            else:
                self._temp_message("Недостаточно жетонов!")

    def _temp_message(self, msg):
        old = self.dialog_text
        self.dialog_text = msg
        pygame.time.set_timer(pygame.USEREVENT+1, 2000, True)
        self._pending = old

    def handle_event(self, event):
        if not self.active:
            return False
        if event.type == pygame.USEREVENT+1:
            if hasattr(self, '_pending'):
                self.dialog_text = self._pending
                del self._pending
            else:
                self._load_random_dialog()
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.dialog_rect.collidepoint(event.pos):
                self._next_dialog()
                return True
            tutor_r = pygame.Rect(
                self.rect.left - self.tutor_size[0] + 40,
                self.rect.centery - self.tutor_size[1]//2 + 30,
                *self.tutor_size
            )
            if not (self.rect.collidepoint(event.pos) or 
                    self.dialog_rect.collidepoint(event.pos) or 
                    tutor_r.collidepoint(event.pos)):
                self.close()
                return True
        for btn in self.buttons:
            btn.handle_event(event)
        return True

    def update(self, dt):
        if not self.active:
            return
        for btn in self.buttons:
            btn.update(dt)

    def draw(self, screen):
        if not self.active:
            return

        # затемнение
        ov = pygame.Surface((self.screen_rect.width, self.screen_rect.height), pygame.SRCALPHA)
        ov.fill((0,0,0,160))
        screen.blit(ov, (0,0))
        # тьютор
        if self.tutor_img:
            tx = self.rect.left - self.tutor_size[0] + 40
            ty = self.rect.centery - self.tutor_size[1]//2 + 50
            screen.blit(self.tutor_img, (tx,ty))
        # окно магазина
        shop = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        shop.fill(self.bg_color)
        pygame.draw.rect(shop, self.border_color, shop.get_rect(), 3)
        title = self.font.render("Улучшения", True, self.text_color)
        shop.blit(title, title.get_rect(center=(self.width//2, 30)))
        y = 80
        for item in self.upgrade_items:
            name_surf = self.small_font.render(item["name"], True, self.highlight_color)
            shop.blit(name_surf, (20,y))
            y += 25
            for line in item["desc_lines"]:
                desc_surf = self.small_font.render(line, True, self.text_color)
                shop.blit(desc_surf, (30,y))
                y += 20
            y += 10
        screen.blit(shop, self.rect.topleft)
        # диалог
        dlg = pygame.Surface((self.width, self.dialog_height), pygame.SRCALPHA)
        dlg.fill(self.dialog_bg_color)
        pygame.draw.rect(dlg, self.dialog_border_color, dlg.get_rect(), 2)
        name_surf = self.small_font.render(self.dialog_speaker, True, self.dialog_name_color)
        dlg.blit(name_surf, (15,10))
        self._render_text(dlg, self.dialog_text, (15,45), self.width-30)
        screen.blit(dlg, self.dialog_rect.topleft)
        for btn in self.buttons:
            btn.draw(screen)

    def _render_text(self, surface, text, pos, max_w):
        words = text.split(' ')
        x,y = pos
        space = self.small_font.size(' ')[0]
        for w in words:
            w_surf = self.small_font.render(w, True, self.dialog_text_color)
            ww = w_surf.get_width()
            if x + ww > max_w:
                x = pos[0]
                y += self.small_font.get_linesize()
            surface.blit(w_surf, (x,y))
            x += ww + space