"""Entry point — run with `python -m asteroid_commander` or via main.py."""
from .game import Game


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
