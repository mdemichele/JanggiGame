"""Play Janggi in the terminal, two players taking turns: python3 JanggiGameMain.py"""
from JanggiGameClass import JanggiGame

RESULTS = {"RED_WON": "Checkmate. Red wins!", "BLUE_WON": "Checkmate. Blue wins!",
           "DRAW": "Draw: the generals were left facing each other."}


def main():
    game = JanggiGame()
    print("Blue is CAPITALS, Red is lowercase. G general, A guard, E elephant, H horse, "
          "R chariot, C cannon, S soldier.")
    print("Type a move like 'a7 a6', or 'pass', or 'quit'.")
    while game.get_game_state() == "UNFINISHED":
        print()
        game.print_board()
        player = game.get_turn()
        check = " (in check)" if game.is_in_check(player) else ""
        try:
            words = input(f"{player.capitalize()}{check}: ").lower().split()
        except EOFError:
            return
        if words == ["quit"]:
            return
        if words == ["pass"]:
            words = ["a1", "a1"]
        if len(words) != 2 or not game.make_move(*words):
            print("That move isn't allowed.")
    print()
    game.print_board()
    print(RESULTS[game.get_game_state()])


if __name__ == "__main__":
    main()
