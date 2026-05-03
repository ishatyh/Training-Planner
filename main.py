# training_planner.py
import json
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

DATA_FILE = Path("data.json")

class TrainingPlannerApp:
    def __init__(self, root):
        self.root = root
        root.title("Training Planner")

        # --- Input frame ---
        frm = ttk.Frame(root, padding=10)
        frm.grid(row=0, column=0, sticky="ew")

        ttk.Label(frm, text="Дата (YYYY-MM-DD):").grid(row=0, column=0, sticky="w")
        self.date_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.date_var, width=15).grid(row=0, column=1, sticky="w", padx=5)

        ttk.Label(frm, text="Тип тренировки:").grid(row=0, column=2, sticky="w")
        self.type_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.type_var, width=20).grid(row=0, column=3, sticky="w", padx=5)

        ttk.Label(frm, text="Длительность (мин):").grid(row=0, column=4, sticky="w")
        self.duration_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.duration_var, width=10).grid(row=0, column=5, sticky="w", padx=5)

        ttk.Button(frm, text="Добавить тренировку", command=self.add_training).grid(row=0, column=6, padx=10)

        # --- Filter frame ---
        ffrm = ttk.Frame(root, padding=(10,0,10,10))
        ffrm.grid(row=1, column=0, sticky="ew")

        ttk.Label(ffrm, text="Фильтр — Тип:").grid(row=0, column=0, sticky="w")
        self.filter_type_var = tk.StringVar()
        ttk.Entry(ffrm, textvariable=self.filter_type_var, width=20).grid(row=0, column=1, sticky="w", padx=5)
        ttk.Label(ffrm, text="Фильтр — Дата (YYYY-MM-DD или часть):").grid(row=0, column=2, sticky="w")
        self.filter_date_var = tk.StringVar()
        ttk.Entry(ffrm, textvariable=self.filter_date_var, width=15).grid(row=0, column=3, sticky="w", padx=5)
        ttk.Button(ffrm, text="Применить фильтр", command=self.apply_filters).grid(row=0, column=4, padx=5)
        ttk.Button(ffrm, text="Сбросить фильтр", command=self.reset_filters).grid(row=0, column=5, padx=5)

        # --- Table ---
        cols = ("date", "type", "duration")
        self.tree = ttk.Treeview(root, columns=cols, show="headings", height=12)
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")
        self.tree.column("date", width=120)
        self.tree.column("type", width=200)
        self.tree.column("duration", width=120, anchor="center")
        self.tree.grid(row=2, column=0, sticky="nsew", padx=10)

        # scrollbar
        sb = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=sb.set)
        sb.grid(row=2, column=1, sticky="ns")

        # --- Buttons save/load/delete ---
        bfrm = ttk.Frame(root, padding=10)
        bfrm.grid(row=3, column=0, sticky="ew")
        ttk.Button(bfrm, text="Сохранить в JSON", command=self.save_to_json).grid(row=0, column=0, padx=5)
        ttk.Button(bfrm, text="Загрузить из JSON", command=self.load_from_json).grid(row=0, column=1, padx=5)
        ttk.Button(bfrm, text="Удалить выделенное", command=self.delete_selected).grid(row=0, column=2, padx=5)
        ttk.Button(bfrm, text="Очистить все", command=self.clear_all).grid(row=0, column=3, padx=5)

        # Configure resizing
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        # Internal data list
        self.data = []
        self.load_from_json()

    # Validation helpers
    def validate_date(self, date_text):
        try:
            datetime.strptime(date_text, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def validate_duration(self, duration_text):
        try:
            v = float(duration_text)
            return v > 0
        except ValueError:
            return False

    # Add training
    def add_training(self):
        date = self.date_var.get().strip()
        ttype = self.type_var.get().strip()
        duration = self.duration_var.get().strip()

        if not date or not ttype or not duration:
            messagebox.showerror("Ошибка", "Все поля обязателны.")
            return

        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Дата должна быть в формате YYYY-MM-DD.")
            return

        if not self.validate_duration(duration):
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом.")
            return

        entry = {"date": date, "type": ttype, "duration": float(duration)}
        self.data.append(entry)
        self.insert_row(entry)
        # clear inputs
        self.date_var.set("")
        self.type_var.set("")
        self.duration_var.set("")

    def insert_row(self, entry):
        self.tree.insert("", "end", values=(entry["date"], entry["type"], entry["duration"]))

    # Filters
    def apply_filters(self):
        ftype = self.filter_type_var.get().strip().lower()
        fdate = self.filter_date_var.get().strip()
        # clear view
        for i in self.tree.get_children():
            self.tree.delete(i)
        for entry in self.data:
            if ftype and ftype not in entry["type"].lower():
                continue
            if fdate and fdate not in entry["date"]:
                continue
            self.insert_row(entry)

    def reset_filters(self):
        self.filter_type_var.set("")
        self.filter_date_var.set("")
        self.refresh_view()

    def refresh_view(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for entry in self.data:
            self.insert_row(entry)

    # JSON save/load
    def save_to_json(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Готово", f"Сохранено в {DATA_FILE}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

    def load_from_json(self):
        if not DATA_FILE.exists():
            self.data = []
            self.refresh_view()
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            # basic validation of loaded data
            valid = []
            for item in loaded:
                if ("date" in item and "type" in item and "duration" in item
                        and self.validate_date(item["date"])
                        and isinstance(item["type"], str)
                        and isinstance(item["duration"], (int, float)) and item["duration"] > 0):
                    valid.append({"date": item["date"], "type": item["type"], "duration": float(item["duration"])})
            self.data = valid
            self.refresh_view()
            messagebox.showinfo("Готово", f"Загружено {len(self.data)} записей.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить: {e}")

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        for item in sel:
            vals = self.tree.item(item, "values")
            # remove first match from data
            for d in self.data:
                if (d["date"], d["type"], str(d["duration"])) == (vals[0], vals[1], vals[2]):
                    self.data.remove(d)
                    break
            self.tree.delete(item)

    def clear_all(self):
        if messagebox.askyesno("Подтвердите", "Удалить все записи?"):
            self.data = []
            self.refresh_view()

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlannerApp(root)
    root.mainloop()
