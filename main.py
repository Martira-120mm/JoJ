import pygame
import sys
import os

from core.settings import *
from core.game_state import StateManager
from core.resources import ResourceManager
from core.save_load import load, save
from entities.player import Player
from states.cabinet_state import CabinetState
from states.corridor_state import CorridorState
from states.tutor_state import TutorState
from states.ending_state import EndingState
from states.menu_state import MenuState


def resource_path(relative_path):
    try:
        base = sys._MEIPASS
    except Exception:
        base = os.path.abspath(".")
    return os.path.join(base, relative_path)



def get_scale_and_offset(real_size, virtual_size):
    real_w, real_h = real_size
    virt_w, virt_h = virtual_size
    scale = min(real_w / virt_w, real_h / virt_h)
    new_w = int(virt_w * scale)
    new_h = int(virt_h * scale)
    off_x = (real_w - new_w) // 2
    off_y = (real_h - new_h) // 2
    return scale, off_x, off_y


def virtualize_event(event, scale, off_x, off_y):
    if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        real_x, real_y = event.pos
        virt_x = int((real_x - off_x) / scale)
        virt_y = int((real_y - off_y) / scale)
        new_event = pygame.event.Event(event.type, **{k: v for k, v in event.dict.items() if k != 'pos'})
        new_event.pos = (virt_x, virt_y)
        return new_event
    return event


def aspect_scale(virtual_surf, target_size):
    virt_w, virt_h = virtual_surf.get_size()
    target_w, target_h = target_size
    scale = min(target_w / virt_w, target_h / virt_h)
    new_w = int(virt_w * scale)
    new_h = int(virt_h * scale)
    scaled = pygame.transform.scale(virtual_surf, (new_w, new_h))
    result = pygame.Surface(target_size)
    result.fill(BLACK)
    x = (target_w - new_w) // 2
    y = (target_h - new_h) // 2
    result.blit(scaled, (x, y))
    return result


def initialize_game():
    pygame.init()
    pygame.mixer.init()
    real_screen = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Дипломный клик")
    virtual_screen = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
    clock = pygame.time.Clock()
    ResourceManager.load_all()
    save_data = load(SAVE_PATH)
    player = Player(save_data)
    sm = StateManager()
    sm.add_state("cabinet", CabinetState(player, sm))
    sm.add_state("corridor", CorridorState(player, sm))
    sm.add_state("tutor", TutorState(player, sm))
    sm.add_state("ending", EndingState(player, sm))
    sm.add_state("menu", MenuState(sm))
    sm.change_state("menu")
    return real_screen, virtual_screen, clock, sm, player


def main():
    real_screen, virtual_screen, clock, sm, player = initialize_game()
    running = True
    fullscreen = False
    window_size = [VIRTUAL_WIDTH, VIRTUAL_HEIGHT]
    while running:
        dt = clock.tick(FPS) / 1000.0
        real_size = real_screen.get_size()
        scale, off_x, off_y = get_scale_and_offset(real_size, (VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
        events = pygame.event.get()
        virt_events = []
        for ev in events:
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        real_screen = pygame.display.set_mode((0,0), pygame.FULLSCREEN)
                    else:
                        real_screen = pygame.display.set_mode(window_size, pygame.RESIZABLE)
                elif ev.key == pygame.K_F3:
                    Debug.show_ar = not Debug.show_ar
                    print(f"[DEBUG] show_areas = {Debug.show_ar}")
            elif ev.type == pygame.VIDEORESIZE:
                if not fullscreen:
                    w, h = ev.size
                    if w < MIN_WINDOW_WIDTH or h < MIN_WINDOW_HEIGHT:
                        w = max(w, MIN_WINDOW_WIDTH)
                        h = max(h, MIN_WINDOW_HEIGHT)
                    real_screen = pygame.display.set_mode((w, h), pygame.RESIZABLE)
                    window_size = [w, h]
            else:
                virt_events.append(virtualize_event(ev, scale, off_x, off_y))
        sm.handle_events(virt_events)
        sm.update(dt)
        virtual_screen.fill(BLACK)
        sm.draw(virtual_screen)
        final = aspect_scale(virtual_screen, real_size)
        real_screen.blit(final, (0,0))
        pygame.display.flip()
    if not player.is_game_finished():
        save(player.to_dict(), SAVE_PATH)
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()