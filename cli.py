import tkinter as tk
from awale.app import AwaleApp


def main():
    root = tk.Tk()
    app = AwaleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
