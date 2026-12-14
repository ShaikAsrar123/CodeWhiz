"""Entry point for CodeWhiz – Coding Habit Monitor."""

from codewhiz.menu_controller import MenuController


def main() -> None:
    """Launch the CodeWhiz console application."""
    controller = MenuController()
    controller.run()


if __name__ == "__main__":
    main()
