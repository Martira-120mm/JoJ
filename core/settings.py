import os
import sys

MIN_WINDOW_WIDTH = 240
MIN_WINDOW_HEIGHT = 240
VIRTUAL_WIDTH = 1080
VIRTUAL_HEIGHT = 720
SCREEN_WIDTH = VIRTUAL_WIDTH
SCREEN_HEIGHT = VIRTUAL_HEIGHT
FPS = 60
MAX_ENERGY = 100
ENERGY_REGEN_RATE = 1
BASE_CLICKS_PER_TOKEN = 20
COURSE_STEP = [800, 1200, 2000]
COURSE_N_VALUES = [0, 10, 20, 0]
UPGRADE_COST_MULTIPLIER = 100
AUTOSAVE_CLICKS_INTERVAL = 20
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
DARK_BLUE = (0, 0, 128)
EXIT_BUTTON_COLOR = (180, 0, 0)
SOUND_VOLUME = 0.7
MUSIC_VOLUME = 0.05
current_sound_volume = SOUND_VOLUME
current_music_volume = MUSIC_VOLUME
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_dir():
    if getattr(sys, 'frozen', False):

        base = os.path.dirname(sys.executable)
    else:
        base = BASE_DIR
    return base
SAVE_DIR = get_dir()
DATA_DIR = os.path.join(SAVE_DIR, "data")
SAVE_PATH = os.path.join(DATA_DIR, "save.json")
DIALOGS_PATH = os.path.join(BASE_DIR, "data", "dialogs.json")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")



class Debug:
    show_ar = False