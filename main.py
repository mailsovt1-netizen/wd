import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk


class WeatherDiaryApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.root.geometry("750x550")  # Немного увеличили высоту для кнопки удаления

        self.file_path = "weather_data.json"
        self.records = self.load_data()

        self.create_widgets()
        self.update_table(self.records)

    def load_data(self):
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return []
        return []

    def save_data(self):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self.records, f, ensure_ascii=False, indent=4)

    def create_widgets(self):
        # --- Панель ввода данных ---
        input_frame = tk.LabelFrame(self.root, text=" Добавление записи ")
        input_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(input_frame, text="Дата (ДД.ММ.ГГГГ):").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        self.entry_date = tk.Entry(input_frame, width=12)
        self.entry_date.grid(row=0, column=1, padx=5, pady=5)
        self.entry_date.insert(0, datetime.now().strftime("%d.%m.%Y"))

        tk.Label(input_frame, text="Температура (°C):").grid(
            row=0, column=2, padx=5, pady=5, sticky="w"
        )
        self.entry_temp = tk.Entry(input_frame, width=8)
        self.entry_temp.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(input_frame, text="Осадки:").grid(
            row=0, column=4, padx=5, pady=5, sticky="w"
        )
        self.var_precipitation = tk.StringVar(value="Нет")
        self.combo_precip = ttk.Combobox(
            input_frame,
            textvariable=self.var_precipitation,
            values=["Да", "Нет"],
            width=5,
            state="readonly",
        )
        self.combo_precip.grid(row=0, column=5, padx=5, pady=5)

        tk.Label(input_frame, text="Описание:").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        self.entry_desc = tk.Entry(input_frame, width=50)
        self.entry_desc.grid(row=1, column=1, columnspan=4, padx=5, pady=5)

        btn_add = tk.Button(
            input_frame,
            text="Добавить",
            command=self.add_record,
            bg="#4CAF50",
            fg="white",
        )
        btn_add.grid(row=1, column=5, padx=5, pady=5, sticky="e")

        # --- Панель фильтрации ---
        filter_frame = tk.LabelFrame(self.root, text=" Фильтрация ")
        filter_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(filter_frame, text="Дата:").grid(
            row=0, column=0, padx=5, pady=5
        )
        self.entry_filter_date = tk.Entry(filter_frame, width=12)
        self.entry_filter_date.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(filter_frame, text="Т° выше, чем:").grid(
            row=0, column=2, padx=5, pady=5
        )
        self.entry_filter_temp = tk.Entry(filter_frame, width=6)
        self.entry_filter_temp.grid(row=0, column=3, padx=5, pady=5)

        btn_filter = tk.Button(
            filter_frame, text="Применить", command=self.apply_filter
        )
        btn_filter.grid(row=0, column=4, padx=5, pady=5)

        btn_reset = tk.Button(
            filter_frame, text="Сбросить", command=self.reset_filter
        )
        btn_reset.grid(row=0, column=5, padx=5, pady=5)

        # --- Таблица для вывода ---
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("date", "temp", "precip", "desc")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings"
        )

        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура (°C)")
        self.tree.heading("precip", text="Осадки")
        self.tree.heading("desc", text="Описание")

        self.tree.column("date", width=100, anchor="center")
        self.tree.column("temp", width=120, anchor="center")
        self.tree.column("precip", width=80, anchor="center")
        self.tree.column("desc", width=350, anchor="w")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- Панель управления (Удаление) ---
        control_frame = tk.Frame(self.root)
        control_frame.pack(fill="x", padx=10, pady=5)

        btn_delete = tk.Button(
            control_frame,
            text="Удалить выбранную запись",
            command=self.delete_record,
            bg="#f44336",
            fg="white",
        )
        btn_delete.pack(side="right", padx=5, pady=5)

    def validate_inputs(self, date, temp, desc):
        try:
            datetime.strptime(date, "%d.%m.%Y")
        except ValueError:
            messagebox.showerror(
                "Ошибка", "Неверный формат даты! Используйте ДД.ММ.ГГГГ"
            )
            return False

        try:
            float(temp)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом!")
            return False

        if not desc.strip():
            messagebox.showerror(
                "Ошибка", "Описание погоды не должно быть пустым!"
            )
            return False

        return True

    def add_record(self):
        date = self.entry_date.get()
        temp = self.entry_temp.get()
        precip = self.var_precipitation.get()
        desc = self.entry_desc.get()

        if self.validate_inputs(date, temp, desc):
            new_record = {
                "date": date,
                "temp": float(temp),
                "precip": precip,
                "desc": desc.strip(),
            }
            self.records.append(new_record)
            self.save_data()
            self.update_table(self.records)

            self.entry_temp.delete(0, tk.END)
            self.entry_desc.delete(0, tk.END)

    def delete_record(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning(
                "Внимание", "Пожалуйста, выберите запись для удаления из таблицы!"
            )
            return

        # Подтверждение удаления
        confirm = messagebox.askyesno(
            "Подтверждение", "Вы уверены, что хотите удалить выбранную запись?"
        )
        if not confirm:
            return

        # Получаем данные выбранной строки
        item_values = self.tree.item(selected_item, "values")

        # Находим и удаляем запись из основного списка
        # item_values возвращает кортеж строк, температуру нужно очистить от строки ' °C' и перевести во float
        date = item_values[0]
        temp = float(item_values[1].replace(" °C", ""))
        precip = item_values[2]
        desc = item_values[3]

        for r in self.records:
            if (
                r["date"] == date
                and r["temp"] == temp
                and r["precip"] == precip
                and r["desc"] == desc
            ):
                self.records.remove(r)
                break

        self.save_data()
        self.reset_filter()  # Сбрасываем фильтр, чтобы обновить общую таблицу

    def update_table(self, data_list):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in data_list:
            self.tree.insert(
                "",
                "end",
                values=(r["date"], f"{r['temp']} °C", r["precip"], r["desc"]),
            )

    def apply_filter(self):
        filter_date = self.entry_filter_date.get().strip()
        filter_temp = self.entry_filter_temp.get().strip()

        filtered = self.records

        if filter_date:
            filtered = [r for r in filtered if r["date"] == filter_date]

        if filter_temp:
            try:
                t_limit = float(filter_temp)
                filtered = [r for r in filtered if r["temp"] > t_limit]
            except ValueError:
                messagebox.showerror(
                    "Ошибка", "Фильтр температуры должен содержать число!"
                )
                return

        self.update_table(filtered)

    def reset_filter(self):
        self.entry_filter_date.delete(0, tk.END)
        self.entry_filter_temp.delete(0, tk.END)
        self.update_table(self.records)


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()
