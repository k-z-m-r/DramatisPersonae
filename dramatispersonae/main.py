"""The app's entry point."""

from dramatispersonae.app import App


def main() -> None:
    """Open the main window and run the app until it is closed."""
    App().mainloop()


if __name__ == "__main__":
    main()
