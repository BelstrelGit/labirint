# labyrinth_game/utils.py
"""
Вспомогательные функции: описание комнаты, помощь, загадки и победа.
"""
import math

from labyrinth_game.constants import EVENT_PROBABILITY, ROOMS
from labyrinth_game.player_actions import get_input


def describe_current_room(game_state: dict) -> None:
    """Выводит информацию о текущей комнате."""
    room_id = game_state['current_room']
    room = ROOMS[room_id]

    print(f"\n== {room_id.upper()} ==")
    print(room['description'])

    if room['items']:
        print("Заметные предметы:", ", ".join(room['items']))

    exits_str = ", ".join(room['exits'].keys())
    print(f"Выходы: {exits_str}")

    if room['puzzle'] is not None:
        print("Кажется, здесь есть загадка (используйте команду solve).")


def show_help(commands: dict) -> None:
    """
    Выводит список доступных команд, форматируя их с выравниванием слева.
    """
    print("\nДоступные команды:")
    for cmd, desc in commands.items():
        print(f"  {cmd:<16} - {desc}")


def _normalize_text(s: str) -> str:
    # простая нормализация: нижний регистр + стрип лишних пробелов
    return " ".join(s.strip().lower().split())


def solve_puzzle(game_state: dict) -> None:
    """
    Решение загадок (кроме treasure_room — там логика в attempt_open_treasure).
    Поддерживает альтернативные ответы (например, '10' и 'десять').
    Награда зависит от комнаты (hall → treasure_key, library → hint_scroll).
    В trap_room при неверном ответе срабатывает ловушка.
    """
    room_id = game_state['current_room']
    if room_id == 'treasure_room':
        print("Здесь решать нечего — попробуйте команду 'solve' для сундука (взлом/ключ).")  # noqa: E501
        return

    room = ROOMS[room_id]
    puzzle = room.get('puzzle')
    if puzzle is None:
        print("Загадок здесь нет.")
        return

    question, right_answer = puzzle
    print(question)

    answer = get_input("Ваш ответ: ")
    if answer == "quit":
        print("Вы прерываете попытку разгадать загадку.")
        return

    # --- альтернативные ответы по комнатам/типам загадок
    # базовый правильный ответ:
    valid_answers = {_normalize_text(right_answer)}

    # дополнительные варианты
    # числовая загадка '10' → принять и 'десять'
    if _normalize_text(right_answer) == "10":
        valid_answers.update({"десять"})

    # для trap_room — фраза "шаг шаг шаг" (нормализуем пробелы)
    if room_id == "trap_room":
        valid_answers.update({"шаг шаг шаг"})

    user = _normalize_text(answer)

    if user in valid_answers:
        print("Верно! Загадка решена.")
        # запретить повторное решение
        room['puzzle'] = None

        # награда по комнате
        rewards_map = {
            'hall': 'treasure_key',
            'library': 'hint_scroll',
            # для остальных можем оставить без наград
        }
        reward = rewards_map.get(room_id)
        if reward and reward not in game_state['player_inventory']:
            game_state['player_inventory'].append(reward)
            print(f"Вы получили: {reward}")
        else:
            # если награды не предусмотрено — просто сообщим
            if not reward:
                print("Секретных призов здесь не нашлось, но вы продвинулись дальше.")
        return

    # --- неверный ответ
    print("Неверно. Попробуйте снова.")

    # в trap_room при неверном ответе — ловушка
    if room_id == "trap_room":
        trigger_trap(game_state)


def attempt_open_treasure(game_state: dict) -> None:
    """
    Логика победы в treasure_room.
    - Если у игрока есть 'treasure_key' → открыть сундук и победить.
    - Иначе предложить ввести код из puzzle в комнате.
    - Нельзя забирать сундук командой 'take' (обрабатывается в take_item).
    """
    room_id = game_state['current_room']
    if room_id != 'treasure_room':
        # На всякий случай: эта функция имеет смысл только здесь
        print("Здесь нечего открывать.")
        return

    room = ROOMS[room_id]
    inventory = game_state['player_inventory']

    if 'treasure_chest' not in room['items']:
        print("Сундук уже открыт.")
        return

    if 'treasure_key' in inventory:
        print("Вы применяете ключ, и замок щёлкает. Сундук открыт!")
        room['items'].remove('treasure_chest')
        print("В сундуке сокровище! Вы победили!")
        game_state['game_over'] = True
        return

    # Ключа нет — предложим попытку ввода кода (взлом)
    print("Сундук заперт. У вас нет ключа.")
    choice = get_input("Ввести код? (да/нет): ").strip().lower()
    if choice not in ('да', 'yes', 'y'):
        print("Вы отступаете от сундука.")
        return

    puzzle = room.get('puzzle')
    if puzzle is None:
        print("Кода нет. Похоже, взлом невозможен.")
        return

    question, right_answer = puzzle
    print(question)
    code = get_input("Код: ").strip().lower()
    if code == right_answer.lower():
        print("Щелчок! Замок поддался.")
        room['items'].remove('treasure_chest')
        print("В сундуке сокровище! Вы победили!")
        game_state['game_over'] = True
    else:
        print("Неверный код.")


def pseudo_random(seed: int, modulo: int) -> int:
    """
    Простейший псевдослучайный генератор на основе синуса.
    Возвращает целое число в диапазоне [0, modulo).

    Аргументы:
        seed — "зерно", например, количество шагов игрока.
        modulo — верхняя граница диапазона случайного числа.
    """
    # масштабируем аргумент синуса для избежания частых повторов
    # после синуса результат лежит в диапазоне [-1, 1],
    # умножаем, чтобы добавить больше шума дробной части
    x = math.sin(seed * 15.555) * 55555.5555
    # берем дробную часть
    fractional_part = x - math.floor(x)

    # масштабируем к диапазону [0, modulo)
    return int(fractional_part * modulo)


def trigger_trap(game_state: dict) -> None:
    """
    Имитация срабатывания ловушки.
    - Если инвентарь не пуст: случайным образом
    теряем один предмет (через pseudo_random).
    - Если пуст: получаем "урон" — детерминированный бросок в диапазоне [0, 10).
      При значении < 3 — поражение и game_over = True, иначе игрок уцелел.
    """
    print("Ловушка активирована! Пол начал дрожать, воздух наполнился пылью...")

    inventory = game_state.get('player_inventory', [])
    steps = int(game_state.get('steps_taken', 0))

    if inventory:
        modulo = len(inventory)
        idx = pseudo_random(steps, modulo)  # используем кол-во шагов как seed
        lost_item = inventory.pop(idx)
        print(f"Вы едва удержались на ногах и уронили предмет: {lost_item}")
        return

    # Инвентарь пуст — бросаем "кубик" на урон (0..9), порог 3
    # (улучшение - можно задавать уровень порога как сложность игры в константах!)
    # небольшой сдвиг seed, чтобы не совпадать с выбором предмета
    roll = pseudo_random(steps + 42, EVENT_PROBABILITY)
    if roll < 3:
        print("Удар пришёлся слишком больно... Вы теряете сознание. Поражение.")
        game_state['game_over'] = True
    else:
        print("Вы чудом уцелели, хоть колени и дрожат. Идём дальше...")


def random_event(game_state: dict) -> None:
    """
    Создает случайные события, происходящие при перемещении игрока.

    Вероятность появления события мала (~1/10).
    При срабатывании выбирается один из трёх сценариев:
      1. Находка (coin)
      2. Испуг (звуки, проверка на наличие меча)
      3. Ловушка (только в trap_room без факела)
    """
    steps = int(game_state.get('steps_taken', 0))
    current_room = game_state.get('current_room', '')
    inventory = game_state.get('player_inventory', [])
    room = ROOMS.get(current_room, {})

    # Определяем, произойдёт ли событие вообще
    event_chance = pseudo_random(steps, EVENT_PROBABILITY)
    if event_chance != 0:
        return  # ничего не произошло

    # Выбираем тип события (0–2)
    event_type = pseudo_random(steps + 55, 3)

    # Обработка событий
    match event_type:
        case 0:  # Находка монеты
            print("Вы замечаете что-то блестящее на полу... Это монета!")
            if 'coin' not in room.get('items', []):
                room.setdefault('items', []).append('coin')
                print("Монета добавлена в комнату.")
            else:
                print("Похоже, здесь уже лежала монета.")

        case 1:  # Испуг
            print("Вы слышите странный шорох в темноте...")
            if 'sword' in inventory:
                print("Вы подняли меч — существо скрывается в тени.")
            else:
                print("Шорох стихает, но чувство тревоги остаётся.")

        case 2:  # Ловушка
            if current_room == 'trap_room' and 'torch' not in inventory:
                print("Темно... Вы не заметили опасность под ногами!")
                trigger_trap(game_state)
            else:
                print("Лёгкий толчок под ногами, но ловушка не сработала.")
