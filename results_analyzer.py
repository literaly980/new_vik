import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime

class ResultsAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("Анализ результатов")
        self.root.geometry("1000x700")
        self.root.resizable(False, False)
        
        # Цветовая схема
        self.colors = {
            'bg': '#1a1a2e',
            'card': '#16213e',
            'accent': '#9c27b0',
            'text': '#ffffff',
            'success': '#4caf50'
        }
        
        self.root.configure(bg=self.colors['bg'])
        self.setup_ui()
        self.load_results()
    
    def setup_ui(self):
        # Заголовок
        header = tk.Frame(self.root, bg=self.colors['bg'], height=100)
        header.pack(fill='x')
        
        tk.Label(header, text="📈 РЕЗУЛЬТАТЫ ЭКСПЕРИМЕНТОВ",
                font=("Segoe UI", 28, "bold"),
                fg=self.colors['accent'], bg=self.colors['bg']).pack(pady=20)
        
        # Контейнер для таблицы
        table_frame = tk.Frame(self.root, bg=self.colors['card'],
                              highlightbackground=self.colors['accent'],
                              highlightthickness=2)
        table_frame.pack(pady=20, padx=30, fill="both", expand=True)
        
        # Стиль для Treeview
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Custom.Treeview",
                       background=self.colors['card'],
                       foreground=self.colors['text'],
                       fieldbackground=self.colors['card'],
                       borderwidth=0,
                       font=("Segoe UI", 10))
        style.configure("Custom.Treeview.Heading",
                       background=self.colors['accent'],
                       foreground='white',
                       borderwidth=0,
                       font=("Segoe UI", 11, "bold"))
        style.map('Custom.Treeview',
                 background=[('selected', self.colors['accent'])])
        
        # Таблица результатов
        columns = ("Дата", "Модуль", "Среднее время (мс)", "Точность (%)")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                height=18, style="Custom.Treeview")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=230, anchor='center')
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side='right', fill='y', pady=10)
        
        # Кнопки управления
        btn_frame = tk.Frame(self.root, bg=self.colors['bg'])
        btn_frame.pack(pady=15)
        
        buttons = [
            ("📊 Экспорт в Excel", self.export_to_excel, '#4caf50'),
            ("🔄 Обновить", self.load_results, '#2196f3'),
            ("🗑 Очистить все", self.clear_results, '#f44336')
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(btn_frame, text=text,
                           command=command,
                           font=("Segoe UI", 11, "bold"),
                           bg=color, fg='white',
                           relief='flat', cursor='hand2',
                           width=18, height=2,
                           activebackground=color)
            btn.pack(side='left', padx=10)
            
            # Эффект наведения
            btn.bind('<Enter>', lambda e, c=color: e.widget.config(
                highlightbackground='white', highlightthickness=2))
            btn.bind('<Leave>', lambda e: e.widget.config(highlightthickness=0))
    
    def load_results(self):
        self.tree.delete(*self.tree.get_children())
        
        files = ["results_reaction.json", "results_fitts.json", "results_hick.json"]
        
        for file in files:
            if not os.path.exists(file):
                continue
            
            try:
                with open(file, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip():
                            data = json.loads(line)
                            
                            date = datetime.fromisoformat(data["timestamp"]).strftime("%Y-%m-%d %H:%M")
                            module = data.get("mode") or data.get("module", "")
                            avg_time = data.get("avg_reaction_time", 0)
                            
                            accuracy = ""
                            if "correct_count" in data and "total_trials" in data:
                                accuracy = f"{(data['correct_count']/data['total_trials'])*100:.1f}"
                            
                            self.tree.insert("", "end", values=(date, module, f"{avg_time:.2f}", accuracy))
            except Exception as e:
                print(f"Ошибка чтения {file}: {e}")
    
    def export_to_excel(self):
        try:
            from openpyxl import Workbook
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Результаты"
            
            # Заголовки
            headers = ["Дата", "Модуль", "Среднее время (мс)", "Точность (%)"]
            ws.append(headers)
            
            # Данные
            for item in self.tree.get_children():
                values = self.tree.item(item)["values"]
                ws.append(values)
            
            # Сохранение
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            )
            
            if filename:
                wb.save(filename)
                messagebox.showinfo("Успех", f"Результаты экспортированы в:\n{filename}")
        
        except ImportError:
            messagebox.showerror("Ошибка", "Библиотека openpyxl не установлена.\nУстановите: pip install openpyxl")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось экспортировать: {e}")
    
    def clear_results(self):
        if messagebox.askyesno("Подтверждение", "Удалить все результаты?"):
            files = ["results_reaction.json", "results_fitts.json", "results_hick.json"]
            for file in files:
                if os.path.exists(file):
                    os.remove(file)
            self.load_results()
            messagebox.showinfo("Успех", "Все результаты удалены")
