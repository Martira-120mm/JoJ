main.py     инициализация

core/
settings.py     константы, цвета
game_state.py       база для состояний и способ смены состояния
resources.py        загрузка ассетов
save_load.py        сохранение в JSON
utils.py

states/
cabinet_state.py        кабинет
corridor_state.py
tutor_state.py
ending_state.py

entities/
player.py       логика игрока
progression.py      формулы кликов

ui/
button.py       логика кнопок
progress_bar.py     визуальная прогрессия
message_box.py      логика диалогов

data/
dialogs.json        то что выводиться в диалогоах
save.json