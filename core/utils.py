from core.settings import SCREEN_WIDTH, SCREEN_HEIGHT

def clamp(value, min_val, max_val):
    #границы
    if value < min_val:
        return min_val
    if value > max_val:
        return max_val
    return value

def format_number(num):
    # форматирование
    s = f"{num:,}"
    return s.replace(",", " ")

#координаты относительно окна
def rel_x(x_base, base_w=SCREEN_WIDTH):
    return int(SCREEN_WIDTH * x_base / base_w)

def rel_y(y_base, base_h=SCREEN_HEIGHT):
    return int(SCREEN_HEIGHT * y_base / base_h)

# def get_center(w, h): return (SCREEN_WIDTH//2 - w//2, SCREEN_HEIGHT//2 - h//2)