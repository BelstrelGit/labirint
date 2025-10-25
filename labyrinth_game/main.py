# labyrinth_game/main.py
"""
Точка входа и основной управляющий цикл (процедурная версия).
"""
from labyrinth_game.utils import (
    describe_current_room,
    show_help,
    solve_puzzle,
    attempt_open_treasure,
)
from labyrinth_game.player_actions import (
    get_input,
    show_inventory,
    move_player,
    take_item,
    use_item,
)
from labyrinth_game.constants import COMMANDS



def process_command(game_state: dict, command_line: str) -> None:
    """
    Разбор строки команды и выполнение действия.
    Поддерживаются:
      look, go <dir>, take <item>, use <item>, inventory, solve, help, quit/exit
    """
    command_line = (command_line or "").strip().lower()
    if not command_line:
        return

    parts = command_line.split(maxsplit=1)
    cmd = parts[0]
    arg = parts[1] if len(parts) > 1 else None

    # Односложные команды-направления без "go"
    if cmd in {"north", "south", "east", "west"}:
        move_player(game_state, cmd)
        return

    match cmd:
        case 'look' | 'осмотреться':
            describe_current_room(game_state)

        case 'inventory' | 'инвентарь':
            show_inventory(game_state)

        case 'go':
            move_player(game_state, arg)

        case 'take':
            take_item(game_state, arg)

        case 'use':
            use_item(game_state, arg)
        case "solve":
            if game_state.get("current_room") == "treasure_room":
                attempt_open_treasure(game_state)
            else:
                solve_puzzle(game_state)
        case 'help':
            show_help(COMMANDS)

        case 'quit' | 'exit':
            print("Вы решили покинуть лабиринт. До встречи!")
            game_state['game_over'] = True

        case _:
            print("Неизвестная команда. Введите 'help' для списка.")


def main() -> None:
    """
    Основной игровой цикл.
    """
    game_state = {
        'player_inventory': [],
        'current_room': 'entrance',
        'game_over': False,
        'steps_taken': 0,
    }

    print("Добро пожаловать в Лабиринт сокровищ!")
    print("Введите 'help' для списка команд.\n")

    # Показ стартовой комнаты:
    describe_current_room(game_state)

    # Игровой цикл:
    while not game_state['game_over']:
        cmd = get_input()
        if cmd == "quit":
            print("Вы решили покинуть лабиринт. До встречи!")
            game_state['game_over'] = True
            break

        process_command(game_state, cmd)

    print("\nИгра завершена. Спасибо за игру!")


if __name__ == "__main__":
    main()
