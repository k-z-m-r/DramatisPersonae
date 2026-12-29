"""The app's entry point."""

import tkinter as tk

from dramatispersonae.landing import Landing
from dramatispersonae.logo import load_logo


def main() -> None:
    """Open the main window and run the app until it is closed."""
    root = tk.Tk()
    root.title("DramatisPersonae")
    root.geometry("800x600")
    # Tk on Windows only uses the 16 and 32 pixel icons.
    root.iconphoto(True, load_logo(32), load_logo(16))
    Landing(root).pack(expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
