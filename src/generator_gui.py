import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from cli import build_cartridge
from scanner import SourceNotFoundError


class GeneratorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Генератор картриджа — Атмосферный проигрыватель")
        self.root.resizable(False, False)

        self.source_var = tk.StringVar()
        self.sd_var = tk.StringVar()
        self.csv_var = tk.StringVar()
        self.db_var = tk.StringVar(value="cartridge_journal.db")
        self.header_var = tk.BooleanVar(value=False)

        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 8, "pady": 4}

        # Исходная папка
        row = ttk.Frame(self.root)
        row.grid(row=0, column=0, sticky="ew", **pad)
        ttk.Label(row, text="Исходная папка:", width=18).pack(side="left")
        ttk.Entry(row, textvariable=self.source_var, width=45).pack(side="left", padx=4)
        ttk.Button(row, text="…", width=3,
                   command=self._choose_source).pack(side="left")

        # SD-карта
        row = ttk.Frame(self.root)
        row.grid(row=1, column=0, sticky="ew", **pad)
        ttk.Label(row, text="SD-карта (папка):", width=18).pack(side="left")
        ttk.Entry(row, textvariable=self.sd_var, width=45).pack(side="left", padx=4)
        ttk.Button(row, text="…", width=3,
                   command=self._choose_sd).pack(side="left")

        # metadata.csv
        row = ttk.Frame(self.root)
        row.grid(row=2, column=0, sticky="ew", **pad)
        ttk.Label(row, text="metadata.csv:", width=18).pack(side="left")
        ttk.Entry(row, textvariable=self.csv_var, width=45).pack(side="left", padx=4)
        ttk.Button(row, text="…", width=3,
                   command=self._choose_csv).pack(side="left")

        # Журнал
        row = ttk.Frame(self.root)
        row.grid(row=3, column=0, sticky="ew", **pad)
        ttk.Label(row, text="Журнал (SQLite):", width=18).pack(side="left")
        ttk.Entry(row, textvariable=self.db_var, width=45).pack(side="left", padx=4)

        # Флаг шапки
        row = ttk.Frame(self.root)
        row.grid(row=4, column=0, sticky="w", **pad)
        ttk.Checkbutton(row, text="Добавить комментарий-шапку в playlist.txt",
                        variable=self.header_var).pack(side="left")

        # Кнопка запуска
        row = ttk.Frame(self.root)
        row.grid(row=5, column=0, sticky="ew", **pad)
        self.run_btn = ttk.Button(row, text="Собрать картридж",
                                  command=self._run)
        self.run_btn.pack(side="left")
        self.status = ttk.Label(row, text="", foreground="gray")
        self.status.pack(side="left", padx=8)

        # Лог
        row = ttk.Frame(self.root)
        row.grid(row=6, column=0, sticky="nsew", **pad)
        self.log = tk.Text(row, height=12, width=80, state="disabled",
                           wrap="word", font=("Courier New", 10))
        self.log.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(row, command=self.log.yview)
        scroll.pack(side="right", fill="y")
        self.log.config(yscrollcommand=scroll.set)

    # ---------------- Выбор путей ----------------
    def _choose_source(self):
        path = filedialog.askdirectory(title="Выберите исходную папку")
        if path:
            self.source_var.set(path)

    def _choose_sd(self):
        path = filedialog.askdirectory(title="Выберите SD-карту (папку)")
        if path:
            self.sd_var.set(path)

    def _choose_csv(self):
        path = filedialog.askopenfilename(
            title="Выберите metadata.csv",
            filetypes=[("CSV", "*.csv"), ("Все файлы", "*.*")])
        if path:
            self.csv_var.set(path)

    # ---------------- Лог ----------------
    def _append_log(self, text: str):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    # ---------------- Запуск ----------------
    def _run(self):
        source = self.source_var.get().strip()
        sd = self.sd_var.get().strip()
        csv_path = self.csv_var.get().strip() or None
        db = self.db_var.get().strip() or "cartridge_journal.db"
        with_header = self.header_var.get()

        if not source or not os.path.isdir(source):
            messagebox.showerror("Ошибка", "Укажите существующую исходную папку.")
            return
        if not sd or not os.path.isdir(sd):
            messagebox.showerror("Ошибка", "Укажите существующую папку SD-карты.")
            return

        self.run_btn.config(state="disabled")
        self.status.config(text="Сборка…")
        self._append_log(f"Запуск: source={source}, sd={sd}")

        def worker():
            try:
                result = build_cartridge(source, sd, db,
                                         csv_path=csv_path,
                                         with_header=with_header)
            except SourceNotFoundError as e:
                self.root.after(0, self._on_error, str(e))
                return
            except Exception as e: # noqa: BLE001 — последний рубеж в потоке
                self.root.after(0, self._on_error, f"{type(e).__name__}: {e}")
                return
            self.root.after(0, self._on_done, result)

        threading.Thread(target=worker, daemon=True).start()

    def _on_done(self, result):
        self.run_btn.config(state="normal")
        self.status.config(text=f"Готово: id={result.cartridge_id}, статус={result.status}")
        self._append_log(f"Картридж собран: id={result.cartridge_id}, статус={result.status}")
        if result.errors:
            self._append_log(f"Ошибок валидации: {len(result.errors)}")
            for e in result.errors:
                self._append_log(f"  [{e.file_name}] {e.error_code}: {e.message}")
        else:
            self._append_log("Ошибок нет.")
        messagebox.showinfo("Готово", f"Картридж собран.\nСтатус: {result.status}")

    def _on_error(self, message: str):
        self.run_btn.config(state="normal")
        self.status.config(text="Ошибка")
        self._append_log(f"Ошибка: {message}")
        messagebox.showerror("Ошибка", message)


if __name__ == "__main__":
    root = tk.Tk()
    GeneratorApp(root)
    root.mainloop()