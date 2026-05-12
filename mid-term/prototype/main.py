"""Top-level launcher — lets PyInstaller target a single script file."""
from asteroid_commander.game import Game


if __name__ == "__main__":
    Game().run()
