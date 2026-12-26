"""Desktop entry point."""
import sys
import tkinter as tk
from lxcommitpier import launch


def main():
    window = tk.Tk()
    app = launch(window)
    if sys.argv[1:] == ["--demo"]:
        window.after(50, app.practice.invoke)
    window.mainloop()


if __name__ == "__main__":
    main()
