"""The app's entry point."""

import tkinter as tk

from dramatispersonae.landing import Landing


def main() -> None:
    """Open the main window and run the app until it is closed."""
    root = tk.Tk()
    root.title("DramatisPersonae")
    root.geometry("800x600")
    Landing(root).pack(expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
