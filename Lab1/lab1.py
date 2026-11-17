import tkinter as tk

import module1
import module2


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lab1")
        self.geometry("520x300")

        self.dialog = None

        menubar = tk.Menu(self)
        menubar.add_command(label="Робота1", command=self.open_work1)
        menubar.add_command(label="Робота2", command=self.open_work2)
        self.config(menu=menubar)

        self.caption = tk.Label(self, text="Результат ще не вибраний", font=("Segoe UI", 12))
        self.caption.pack(expand=True, pady=(60, 0))
        self.result = tk.Label(self, text="", font=("Segoe UI", 24, "bold"), wraplength=480, fg="#0b5394")
        self.result.pack(expand=True, pady=(0, 60))

    def close_dialog(self):
        if self.dialog is not None and self.dialog.winfo_exists():
            self.dialog.destroy()
        self.dialog = None

    def open_work1(self):
        self.close_dialog()
        self.dialog = module1.show(self, self.show_text)

    def open_work2(self):
        self.close_dialog()
        self.dialog = module2.show(self, self.show_number)

    def show_text(self, text):
        self.caption.config(text="Введений текст:")
        self.result.config(text=text)

    def show_number(self, number):
        self.caption.config(text="Вибране число:")
        self.result.config(text=str(number))


if __name__ == "__main__":
    MainWindow().mainloop()