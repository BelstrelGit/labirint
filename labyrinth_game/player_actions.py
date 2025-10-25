# labyrinth_game/player_actions.py
"""
Действия игрока: ввод, перемещение, подбор предметов, инвентарь, использование предметов.
"""  # noqa: E501
from labyrinth_game.constants import ROOMS


def get_input(prompt="> "):
    """Безопасный ввод пользователя."""
    try:
        return input(prompt).strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nВыход из игры.")
        return "quit"


def show_inventory(game_state: dict) -> None:
    """Показать содержимое инвентаря игрока."""
    inv = game_state.get('player_inventory', [])
    if inv:
        print("Инвентарь:", ", ".join(inv))
    else:
        print("Инвентарь пуст.")


def move_player(game_state: dict, direction: str | None) -> None:
    """
    Перемещение по выходам комнаты.
    - Проверяет наличие выхода.
    - Обновляет текущую комнату.
    - Увеличивает счётчик шагов.
    - Показывает описание новой комнаты.
    """
    if not direction:
        print("Куда идти? Пример: go north")
        return

    current_room = game_state['current_room']
    exits = ROOMS[current_room]['exits']

    if direction not in exits:
        print("Нельзя пойти в этом направлении.")
        return

    dest = exits[direction]

    # дверь в treasure_room заперта, нужен rusty_key
    if dest == 'treasure_room' and 'rusty_key' not in game_state['player_inventory']:
        print("Дверь заперта. Нужен ключ, чтобы пройти дальше.")
        return
    elif dest == 'treasure_room' and 'rusty_key' in game_state['player_inventory']:
        print("Вы используете найденный ключ, чтобы открыть путь в комнату сокровищ.")

    # Обновляем состояние и увеличиваем счётчик шагов
    game_state['current_room'] = dest
    game_state['steps_taken'] += 1

    # Ленивые импорты, чтобы не создать циклическую зависимость
    from labyrinth_game.utils import describe_current_room, random_event

    # Показываем новую комнату и проверяем случайные события
    describe_current_room(game_state)
    random_event(game_state)


def take_item(game_state: dict, item_name: str | None) -> None:
    """
    Поднять предмет из текущей комнаты:
    - Проверяет, есть ли предмет.
    - Перекладывает в инвентарь.
    """
    if not item_name:
        print("Что взять? Пример: take torch")
        return

    # Нельзя поднимать сундук
    if item_name == 'treasure_chest':
        print("Вы не можете поднять сундук, он слишком тяжелый.")
        return

    room = ROOMS[game_state['current_room']]
    items = room['items']

    if item_name not in items:
        print("Такого предмета здесь нет.")
        return

    items.remove(item_name)
    game_state['player_inventory'].append(item_name)
    print(f"Вы подняли: {item_name}")


def use_item(game_state: dict, item_name: str | None) -> None:
    """
    Использование предмета из инвентаря.
    Специфика:
      - torch  → стало светлее
      - sword  → прибавляет уверенности (сообщение)
      - bronze_box → открываем; добавляем 'rusty_key' в инвентарь, если его нет
      - иное → неясно, как использовать
    """
    if not item_name:
        print("Что использовать? Пример: use torch")
        return

    inv = game_state['player_inventory']
    if item_name not in inv:
        print("У вас нет такого предмета.")
        return

    match item_name:
        case 'torch':
            print("Вы подняли факел повыше — стало светлее и спокойнее.")
        case 'sword':
            print("Вы крепче сжимаете меч — чувствуете прилив уверенности.")
        case 'bronze_box':
            if 'rusty_key' not in inv:
                inv.append('rusty_key')
                print("Вы открыли бронзовую шкатулку и нашли внутри ржавый ключ (rusty_key).")  # noqa: E501
            else:
                print("Шкатулка пуста.")
        case _:
            print("Вы не знаете, как использовать этот предмет.")
